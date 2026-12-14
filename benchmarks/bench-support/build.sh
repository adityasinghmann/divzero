#!/usr/bin/env bash
# Compiles the bench-only Spring hooks against the application jar's own dependencies.
# Output: benchmarks/bench-support/target/bench-support.jar (target/ is git-ignored).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
app_jar="$repo/api/target/divzero-api-1.0.0.jar"
[ -f "$app_jar" ] || { echo "missing $app_jar - run: (cd api && mvn -DskipTests package)"; exit 1; }

rm -rf "$here/target"
mkdir -p "$here/target/app" "$here/target/classes"
(cd "$here/target/app" && jar xf "$app_jar" BOOT-INF/lib)

# Windows javac (Git Bash) needs native paths and ';' as the separator.
sep=":"; native() { printf '%s' "$1"; }
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) sep=";"; native() { cygpath -w "$1"; };; esac
cp=""
for j in "$here"/target/app/BOOT-INF/lib/*.jar; do cp="${cp}${cp:+$sep}$(native "$j")"; done

javac --release 17 -proc:none -cp "$cp" -d "$here/target/classes" \
  $(find "$here/src" -name '*.java')
jar cf "$here/target/bench-support.jar" -C "$here/target/classes" .
rm -rf "$here/target/app"
echo "built $here/target/bench-support.jar"
