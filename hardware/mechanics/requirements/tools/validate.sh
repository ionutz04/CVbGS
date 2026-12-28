#!/bin/bash
# Checks the model with the SysML v2 Pilot Implementation. Used with Java 27. The first run downloads the validator (126 MB).
set -euo pipefail
cd "$(dirname "$0")/.."
release=2026-10 version=0.64.0 cache=${XDG_CACHE_HOME:-$HOME/.cache}/sysml-v2-pilot
dir=$cache/$version
if [ ! -d "$dir/sysml" ]; then
  mkdir -p "$dir"
  curl -fL --progress-bar -o "$dir/kernel.zip" \
    "https://github.com/Systems-Modeling/SysML-v2-Pilot-Implementation/releases/download/$release/jupyter-sysml-kernel-$version.zip"
  unzip -q "$dir/kernel.zip" -d "$dir"
fi
java -cp "$dir/sysml/jupyter-sysml-kernel-$version-all.jar" tools/Validate.java "$dir/sysml/sysml.library/" "$PWD"/model/*.sysml 2>/dev/null | grep -v "^Reading "
