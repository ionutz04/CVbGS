"""Reads the model (model/*.sysml) and draws SVG in the look of SysML 1.x diagrams. Python standard library only."""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------- the model
class Node:
    """One statement of the model with everything inside its braces."""

    def __init__(self, head, parent):
        self.head, self.parent, self.children, self.doc = " ".join(head.split()), parent, [], ""
        h = re.sub(r"^((private|abstract|in|out|inout|ref|end)\s+)+", "", self.head)
        m = re.match(r"(verification def|use case|part def|item def|port def|enum def|action def|state def|constraint def|occurrence def"
                     r"|\w+|#\w+ \w+)\b\s*(.*)", h)
        self.kind, rest = (m[1], m[2]) if m else ("", h)
        rest = re.sub(r"^redefines\s+", "", rest)
        m = re.match(r"<'([^']+)'>\s*(.*)", rest)
        self.id, rest = (m[1], m[2]) if m else ("", rest)
        m = re.match(r"('[^']+'|[\w-]+)\s*(.*)", rest)
        self.name, self.rest = (m[1].strip("'"), m[2]) if m else ("", rest)

    @property
    def type(self):
        m = re.match(r":\s*~?((?:[\w]+::)*(?:'[^']+'|\w+))", self.rest)
        return m[1].split("::")[-1].strip("'") if m else ""

    @property
    def conjugated(self):
        return bool(re.match(r":\s*~", self.rest))

    @property
    def base(self):
        m = re.match(r":>\s*((?:[\w]+::)*(?:'[^']+'|\w+))", self.rest)
        return m[1].split("::")[-1].strip("'") if m else ""

    @property
    def mult(self):
        m = re.search(r"\[([\d.*]+)\]", self.rest.split("=")[0])
        return m[1] if m else "1"

    @property
    def value(self):
        m = re.search(r"=\s*(.+)$", self.rest)
        return re.sub(r"\s*\[(\w+)\]", r" \1", m[1]).strip() if m else ""

    def of(self, *kinds):
        return [c for c in self.children if c.kind in kinds]

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


def unquote(s):
    return s.strip().strip("'")


def names(path):
    """a.'b c'.d or A::'b' as a list of plain names"""
    return [unquote(p) for p in re.findall(r"'[^']+'|[\w-]+", path)]


class Model:
    def __init__(self, folder=ROOT / "model"):
        self.root = Node("package root", None)
        for f in sorted(pathlib.Path(folder).glob("*.sysml")):
            self._parse(f.read_text())
        self.all = list(self.root.walk())

    def _parse(self, s):
        at, node, head = 0, self.root, ""
        token = re.compile(r"\s*\bdoc\s*/\*(.*?)\*/|//[^\n]*|/\*.*?\*/|('[^'\n]*'|\"[^\"]*\")|([{};])|([^{};'\"/]+|/)", re.S)
        for m in token.finditer(s):
            if m[1] is not None:
                node.doc = " ".join(m[1].split())
            elif m[2]:
                head += m[2]
            elif m[4]:
                head += m[4]
            elif m[3] == ";":
                if head.strip():
                    node.children.append(Node(head, node))
                head = ""
            elif m[3] == "{":
                new = Node(head, node)
                node.children.append(new)
                node, head = new, ""
            elif m[3] == "}":
                if head.strip():
                    node.children.append(Node(head, node))
                head = ""
                node = node.parent

    def get(self, name, *kinds):
        kinds = kinds or ("part def", "item def", "port def", "action def", "state def", "occurrence def", "constraint def", "package", "part",
                          "requirement", "verification def", "use case")
        for k in kinds:
            for n in self.all:
                if n.name == name and n.kind == k:
                    return n
        raise SystemExit(f"not in the model: {name} {kinds}")

    def parts(self, name):
        """The parts of a block, also the inherited ones."""
        n = self.get(name, "part def")
        return (self.parts(n.base) if n.base else []) + n.of("part")

    # ---- relations between requirements and the rest
    def requirements(self):
        return [n for n in self.all if n.kind == "requirement"]

    def derivations(self):
        out = []
        for n in self.all:
            if n.kind == "#derivation connection":
                ends = [names(c.head.split("::>")[1])[-1] for c in n.children]
                out.append((ends[0], ends[1]))
        return out

    def satisfied(self):
        return [(n.parent.name, names(n.head)[-1]) for n in self.all if n.kind == "satisfy"]

    def verified(self):
        out = []
        for n in self.all:
            if n.kind == "verify":
                case = n.parent.parent
                place = next(a.value for a in case.of("attribute") if a.name == "place")
                out.append((case, names(n.head)[-1], place.split("::")[-1]))
        return out

    def edges(self, owner):
        """first a then b / first a if c then b, in an action"""
        out = []
        for n in owner.children:
            m = re.match(r"first ('[^']+'|\w+)(?: if (not )?('[^']+'|\w+))? then ('[^']+'|\w+)$", n.head)
            if m:
                out.append((unquote(m[1]), unquote(m[4]), m[3] and ("not " if m[2] else "") + unquote(m[3])))
        return out

    def transitions(self, owner):
        out = []
        for n in owner.of("transition"):
            m = re.match(r"transition \w+ first ('[^']+'|\w+) accept (.+?) then ('[^']+'|\w+)$", n.head)
            out.append((unquote(m[1]), unquote(m[3]), re.sub(r"\s*\[(\w+)\]", r" \1", unquote(m[2]))))
        return out


# ---------------------------------------------------------------- drawing
FONT = json.loads((ROOT / "tools/font.json").read_text())
FAMILY = "Arial, 'Liberation Sans', Helvetica, sans-serif"
INK, PAPER, FILL, SOFT, GREY = "#000000", "#ffffff", "#fffde7", "#f5f5f5", "#5f5f5f"


def width(s, size=12, style="r"):
    w = FONT[style]
    return sum(w.get(c, 600) for c in s) * size / 1000


def wrap(s, w, size=12, style="r"):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if width(t, size, style) > w and cur:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


class Box:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    def l(self, f=.5): return (self.x, self.y + self.h * f)
    def r(self, f=.5): return (self.x + self.w, self.y + self.h * f)
    def t(self, f=.5): return (self.x + self.w * f, self.y)
    def b(self, f=.5): return (self.x + self.w * f, self.y + self.h)
    def lp(self, d): return (self.x, self.y + d)
    def rp(self, d): return (self.x + self.w, self.y + d)
    def tp(self, d): return (self.x + d, self.y)
    def bp(self, d): return (self.x + d, self.y + self.h)

    @property
    def x2(self): return self.x + self.w
    @property
    def y2(self): return self.y + self.h
    @property
    def cx(self): return self.x + self.w / 2
    @property
    def cy(self): return self.y + self.h / 2


class Diagram:
    """Coordinates are inside the frame. save() adds the frame with its header."""

    def __init__(self, file, kind, header, title, alt=""):
        self.file, self.kind, self.header, self.title = file, kind, header, title
        self.back, self.mid, self.front = [], [], []
        self.texts, self.lines, self.boxes = [], [], []
        self.maxx = self.maxy = 0

    # ---- basic shapes
    def grow(self, x, y):
        self.maxx, self.maxy = max(self.maxx, x), max(self.maxy, y)

    def rect(self, x, y, w, h, fill=FILL, rx=0, dash=None, stroke=INK, sw=1, leaf=True, layer=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        (layer if layer is not None else self.mid).append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        b = Box(x, y, w, h)
        if leaf:
            self.boxes.append(b)
        self.grow(x + w, y + h)
        return b

    def text(self, x, y, s, size=12, style="r", anchor="start", fill=INK, bg=False):
        w = width(s, size, style)
        x0 = x - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
        if bg:
            self.front.append(f'<rect x="{x0 - 2:.1f}" y="{y - size * .82:.1f}" width="{w + 4:.1f}" height="{size * 1.08:.1f}" fill="{PAPER}"/>')
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        st = (' font-weight="bold"' if "b" in style else "") + (' font-style="italic"' if "i" in style else "")
        self.front.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{a}{st} fill="{fill}">{html.escape(s)}</text>')
        self.texts.append((x0, y - size * .74, x0 + w, y + size * .2, s, bg))
        self.grow(x0 + w, y + 4)

    def para(self, x, y, s, w, size=12, style="r", anchor="start", lead=1.25, fill=INK):
        for i, l in enumerate(wrap(s, w, size, style)):
            self.text(x, y + i * size * lead, l, size, style, anchor, fill)
        return y + (len(wrap(s, w, size, style)) - 1) * size * lead

    def line(self, pts, dash=None, start=None, end=None, sw=1, stroke=INK, check=True):
        pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.mid.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        for a, b in zip(pts, pts[1:]):
            if check:
                self.lines.append((*a, *b))
            self.grow(max(a[0], b[0]), max(a[1], b[1]))
        if end:
            self.head(pts[-2], pts[-1], end)
        if start:
            self.head(pts[1], pts[0], start)

    def head(self, a, b, kind):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = (dx * dx + dy * dy) ** .5 or 1
        ux, uy = dx / n, dy / n
        p = lambda back, side: f"{b[0] - ux * back - uy * side:.1f},{b[1] - uy * back + ux * side:.1f}"     # noqa: E731
        if kind == "open":
            s = f'<polyline points="{p(9, 4.5)} {p(0, 0)} {p(9, -4.5)}" fill="none" stroke="{INK}"/>'
        elif kind == "solid":
            s = f'<polygon points="{p(9, 4)} {p(0, 0)} {p(9, -4)}" fill="{INK}" stroke="{INK}"/>'
        elif kind == "tri":
            s = f'<polygon points="{p(13, 7)} {p(0, 0)} {p(13, -7)}" fill="{PAPER}" stroke="{INK}"/>'
        elif kind == "diamond":
            s = f'<polygon points="{p(0, 0)} {p(8, 5)} {p(16, 0)} {p(8, -5)}" fill="{INK}" stroke="{INK}"/>'
        elif kind == "plus":
            cx, cy = b[0] - ux * 7, b[1] - uy * 7
            s = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="{PAPER}" stroke="{INK}"/>'
                 f'<path d="M{cx - 7:.1f},{cy:.1f}h14M{cx:.1f},{cy - 7:.1f}v14" stroke="{INK}"/>')
        self.front.append(s)

    def route(self, a, b, how="auto", mid=.5):
        """Right-angled path between two points. how: hvh, vhv, hv, vh or auto (straight if possible)"""
        (x1, y1), (x2, y2) = a, b
        if abs(x1 - x2) < .5 or abs(y1 - y2) < .5:
            return [a, b]
        if how in ("auto", "hvh"):
            x = x1 + (x2 - x1) * mid if abs(mid) <= 1 else mid
            return [a, (x, y1), (x, y2), b]
        if how == "vhv":
            y = y1 + (y2 - y1) * mid if abs(mid) <= 1 else mid
            return [a, (x1, y), (x2, y), b]
        return [a, (x2, y1), b] if how == "hv" else [a, (x1, y2), b]

    def link(self, a, b, label="", how="auto", mid=.5, at=None, anchor="middle", via=None, style="r", **k):
        pts = [a, *via, b] if via else self.route(a, b, how, mid)
        self.line(pts, **k)
        if label:
            if at is None:
                seg = max(zip(pts, pts[1:]), key=lambda s: abs(s[0][0] - s[1][0]) + (abs(s[0][1] - s[1][1])) * .5)
                (x1, y1), (x2, y2) = seg
                if abs(y1 - y2) < .5:
                    at = ((x1 + x2) / 2, y1 - 5)
                else:
                    at, anchor = (x1 + 6, (y1 + y2) / 2 + 4), "start"
            lines = label.split("\n")
            for i, l in enumerate(lines):
                self.text(at[0], at[1] - (len(lines) - 1 - i) * 14, l, 11, style, anchor)

    # ---- SysML shapes
    def compartments(self, x, y, w, heads, comps, fill=FILL, dash=None, rx=0, minh=0):
        """heads: [(text, style)], comps: [(name, [rows])]. Returns the box."""
        rows = [t for t, _ in heads] + [r for _, rs in comps for r in rs] + [n for n, _ in comps]
        need = max([width(t, 12, s) for t, s in heads] + [width(r, 11) for _, rs in comps for r in rs] + [width(n, 11, "i") for n, _ in comps] + [60]) + 16
        w = w or need
        if need > w + .5:
            raise SystemExit(f"{self.file}: '{heads[-1][0]}' needs a width of {need:.0f}, has {w}")
        h = 8 + 15 * len(heads) + 5 + sum((19 if n else 5) + 14 * len(rs) + 5 for n, rs in comps)
        h = max(h, minh)
        b = self.rect(x, y, w, h, fill, rx, dash)
        ty = y + 17
        for t, s in heads:
            self.text(x + w / 2, ty, t, 12, s, "middle")
            ty += 15
        ty = y + 8 + 15 * len(heads) + 5
        for n, rs in comps:
            self.mid.append(f'<path d="M{x:.1f},{ty:.1f}h{w:.1f}" stroke="{INK}"/>')
            if n:
                self.text(x + w / 2, ty + 13, n, 11, "i", "middle")
                ty += 19
            else:
                ty += 5
            for r in rs:
                self.text(x + 8, ty + 9, r, 11)
                ty += 14
            ty += 5
        return b

    def block(self, m, x, y, name, w=None, show=("values",), stereo="block", only=None, minh=0, fill=FILL, doc=False, dash=None):
        n = m.get(name, *(("item def", "port def") if stereo in ("item", "interfaceBlock", "valueType") else ("part def",)))
        comps = []
        for s in show:
            kind = {"values": "attribute", "parts": "part", "ports": "port", "flow properties": "item"}[s]
            rows = []
            for c in n.of(kind):
                if only and c.name not in only:
                    continue
                if s == "values":
                    t = {"DurationValue": "s", "Natural": "Integer"}.get(c.type, c.type)
                    v = c.value.removesuffix(" s") if c.type == "DurationValue" else c.value
                    rows.append(c.name + (f" : {t}" if t else "") + (f" [{c.mult}]" if c.mult != "1" else "") + (f" = {v}" if v else ""))
                elif s == "flow properties":
                    rows.append(c.head.split()[0] + f" {c.name} : {c.type}")
                else:
                    rows.append(f"{c.name} : {'~' if c.conjugated else ''}{c.type}" + (f" [{c.mult}]" if c.mult != "1" else ""))
            if rows:
                comps.append((s, rows))
        heads = [(f"«{stereo}»", "r"), (name, "bi" if n.head.startswith("abstract") else "b")]
        if doc:
            comps.insert(0, ("", wrap(n.doc, (w or 200) - 18, 11)))
        return self.compartments(x, y, w, heads, comps, minh=minh, fill=fill, dash=dash)

    def requirement(self, m, x, y, name, w=230, text=True):
        n = m.get(name, "requirement")
        rows = [f'Id = "{n.id}"'] + (wrap(f'Text = "{n.doc}"', w - 18, 11) if text else [])
        return self.compartments(x, y, w, [("«requirement»", "r"), (n.name, "b")], [("", rows)])

    def compose(self, m, parent, pname, kids, bus=None, start=None):
        """Black-diamond composition from one block down to several. kids: [(box, type name)]"""
        a = start or parent.b()
        bus = bus or a[1] + 34
        xs = [k.cx for k, _ in kids] + [a[0]]
        self.line([a, (a[0], bus)], start="diamond")
        self.line([(min(xs), bus), (max(xs), bus)])
        for k, t in kids:
            p = [c for c in m.parts(pname) if c.type == t]
            if not p:
                raise SystemExit(f"{pname} has no part of type {t}")
            self.line([(k.cx, bus), k.t()], end="open")
            self.text(k.cx + 6, k.y - 6, ", ".join(c.name for c in p), 11)
            self.text(k.cx - 6, k.y - 6, "1" if len(p) == 1 and p[0].mult == "1" else p[0].mult if len(p) == 1 else "1 each", 11, anchor="end")

    def generalize(self, parent, kids, bus=None):
        bus = bus or parent.y2 + 34
        xs = [k.cx for k in kids] + [parent.cx]
        self.line([(parent.cx, bus), parent.b()], end="tri")
        self.line([(min(xs), bus), (max(xs), bus)])
        for k in kids:
            self.line([(k.cx, bus), k.t()])

    def port(self, p, side, label="", arrow="", dist=0, lsize=11):
        """A 12 x 12 port on a border. arrow: in, out, inout. Returns the outer point."""
        x, y = p
        self.front.append(f'<rect x="{x - 6:.1f}" y="{y - 6:.1f}" width="12" height="12" fill="{FILL}" stroke="{INK}"/>')
        dx, dy = {"l": (-1, 0), "r": (1, 0), "t": (0, -1), "b": (0, 1)}[side]
        if arrow:
            s = {"in": -1, "out": 1}.get(arrow, 0)
            def tip(k):     # a small arrow in the direction k along the outward normal
                ex, ey = x + dx * 4 * k, y + dy * 4 * k
                return (f"M{ex - dx * 3 * k - dy * 3:.1f},{ey - dy * 3 * k - dx * 3:.1f}L{ex:.1f},{ey:.1f}"
                        f"L{ex - dx * 3 * k + dy * 3:.1f},{ey - dy * 3 * k + dx * 3:.1f}")
            path = f"M{x - dx * 4:.1f},{y - dy * 4:.1f}L{x + dx * 4:.1f},{y + dy * 4:.1f}" + (tip(s) if s else tip(1) + tip(-1))
            self.front.append(f'<path d="{path}" fill="none" stroke="{INK}"/>')
        if label:
            if side == "l": self.text(x + 10, y + 4, label, lsize)
            elif side == "r": self.text(x - 10, y + 4, label, lsize, anchor="end")
            elif side == "t": self.text(x, y + 18, label, lsize, anchor="middle")
            else: self.text(x, y - 11, label, lsize, anchor="middle")
        return (x + dx * 6, y + dy * 6)

    def flow(self, a, b, label, at=.5, off=-8, anchor="middle"):
        """A filled triangle on a straight piece of a connector, with the name of the item that flows."""
        x, y = a[0] + (b[0] - a[0]) * at, a[1] + (b[1] - a[1]) * at
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = (dx * dx + dy * dy) ** .5
        self.head((x - dx / n * 9, y - dy / n * 9), (x + dx / n * 5, y + dy / n * 5), "solid")
        if abs(dy) < 1:
            self.text(x, y + off, label, 11, anchor=anchor)
        else:
            self.text(x + 9, y + 4, label, 11)

    def note(self, x, y, s, w, size=11):
        ls = wrap(s, w - 18, size)
        h = len(ls) * 14 + 12
        self.mid.append(f'<path d="M{x},{y}h{w - 10}l10,10v{h - 10}h{-w}z" fill="{PAPER}" stroke="{INK}"/><path d="M{x + w - 10},{y}v10h10" fill="none" stroke="{INK}"/>')
        for i, l in enumerate(ls):
            self.text(x + 8, y + 16 + i * 14, l, size)
        self.boxes.append(Box(x, y, w, h))
        self.grow(x + w, y + h)
        return Box(x, y, w, h)

    def region(self, x, y, w, h, title, stereo="", dash=None, fill=PAPER, align="middle"):
        """A box around others."""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.back.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}"{d}/>')
        ty = y + 17
        for t, s in ((f"«{stereo}»", "r"), (title, "b")) if stereo else ((title, "b"),):
            self.text(x + w / 2 if align == "middle" else x + 10, ty, t, 12, s, align)
            ty += 15
        self.grow(x + w, y + h)
        return Box(x, y, w, h)

    # ---- result
    def problems(self):
        out = []
        T = self.texts
        for i, a in enumerate(T):
            for b in T[i + 1:]:
                if min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1:
                    out.append(f"text over text: '{a[4]}' / '{b[4]}'")
            if a[0] < 0 or a[1] < -2:
                out.append(f"text outside: '{a[4]}'")
            if not a[5]:
                for x1, y1, x2, y2 in self.lines:
                    if min(x1, x2) < a[2] - 1 and max(x1, x2) > a[0] + 1 and min(y1, y2) < a[3] - 1 and max(y1, y2) > a[1] + 1 and (x1 == x2 or y1 == y2):
                        out.append(f"line over text: '{a[4]}' line {x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}")
            for b in self.boxes:
                x, y = min(a[2], b.x2) - max(a[0], b.x), min(a[3], b.y2) - max(a[1], b.y)
                if x > 1 and y > 1 and (x < a[2] - a[0] - 1 or y < a[3] - a[1] - 1):
                    out.append(f"text crosses the edge of a box: '{a[4]}'")
        for b in self.boxes:
            for x1, y1, x2, y2 in self.lines:
                if min(x1, x2) < b.x2 - 3 and max(x1, x2) > b.x + 3 and min(y1, y2) < b.y2 - 3 and max(y1, y2) > b.y + 3:
                    out.append(f"line through a box at {b.x:.0f},{b.y:.0f}: {x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}")
        for i, a in enumerate(self.boxes):
            for b in self.boxes[i + 1:]:
                if min(a.x2, b.x2) - max(a.x, b.x) > 1 and min(a.y2, b.y2) - max(a.y, b.y) > 1:
                    out.append(f"boxes overlap at {b.x:.0f},{b.y:.0f}")
        return [f"{self.file}: {p}" for p in dict.fromkeys(out)]

    def save(self, folder=ROOT / "diagrams"):
        pad, top = 24, 46
        head = [(self.kind, "b"), (" " + self.header + " ", "r"), (f"[ {self.title} ]", "r")]
        hw = sum(width(t, 12, s) for t, s in head) + 22
        w, h = max(self.maxx + 2 * pad, hw + 40), self.maxy + top + pad
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 8:.0f}" height="{h + 8:.0f}" viewBox="0 0 {w + 8:.0f} {h + 8:.0f}" '
               f'font-family="{FAMILY}">', f'<title>{html.escape(self.kind + " " + self.header + " [" + self.title + "]")}</title>',
               f'<rect width="100%" height="100%" fill="{PAPER}"/>',
               f'<rect x="4" y="4" width="{w:.0f}" height="{h:.0f}" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>',
               f'<path d="M4,26H{hw - 8:.0f}L{hw + 2:.0f},16V4" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>']
        x = 12
        for t, s in head:
            out.append(f'<text x="{x:.1f}" y="19" font-size="12" xml:space="preserve"{" font-weight=" + chr(34) + "bold" + chr(34) if s == "b" else ""}>{html.escape(t)}</text>')
            x += width(t, 12, s)
        out += [f'<g transform="translate({pad + 4},{top + 4})">', *self.back, *self.mid, *self.front, "</g></svg>"]
        folder.mkdir(exist_ok=True)
        (folder / f"{self.file}.svg").write_text("\n".join(out) + "\n")
        return w + 8
