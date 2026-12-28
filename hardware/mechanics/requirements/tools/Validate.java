import java.nio.file.*;
import org.omg.sysml.interactive.*;

/** Arguments: the folder of the SysML library, then the files of the model in order. Exit code 1 if there are errors. */
public class Validate {
    public static void main(String[] a) throws Exception {
        SysMLInteractive sysml = SysMLInteractive.getInstance();
        sysml.loadLibrary(a[0]);
        boolean bad = false;
        for (int i = 1; i < a.length; i++) {
            SysMLInteractiveResult r = sysml.process(Files.readString(Path.of(a[i])));
            int errors = r.getSyntaxErrors().size() + r.getSemanticErrors().size();
            bad |= errors > 0 || r.getException() != null;
            System.out.println(a[i] + ": " + errors + " errors, " + r.getWarnings().size() + " warnings");
            if (r.getException() != null) System.out.println("   " + r.getException());
            r.getIssues().forEach(x -> System.out.println("   " + x));
        }
        System.exit(bad ? 1 : 0);
    }
}
