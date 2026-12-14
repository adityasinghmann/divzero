#!/usr/bin/env bash
# Item 8: test count, pass rate and JaCoCo line/branch coverage, without touching pom.xml
# (the JaCoCo goals are invoked from the command line; surefire picks up the agent through the
# argLine property that prepare-agent sets). Run with the bench stack stopped: the integration
# tests start their own PostgreSQL and Kafka containers through Testcontainers.
#
# JAVA_TOOL_OPTIONS caps every JVM Maven starts, including surefire's forked test JVM, without
# replacing argLine (which carries the JaCoCo agent). On the 7 GB benchmark machine the uncapped
# fork died with "Native memory allocation (malloc) failed" (results/tests/attempt1-crashed/).
. "$(dirname "$0")/lib.sh"
out="$RESULTS/tests"; mkdir -p "$out"
JACOCO=org.jacoco:jacoco-maven-plugin:0.8.12
reports="$REPO_DIR/api/target/surefire-reports"
machine_state "tests"
marker="$STATE/tests-start.marker"; touch "$marker"
start=$SECONDS
(cd "$REPO_DIR/api" && env -u MSYS_NO_PATHCONV MAVEN_OPTS="-Xmx384m" \
   JAVA_TOOL_OPTIONS="${TEST_JAVA_TOOL_OPTIONS:--Xmx512m -Xss512k -XX:ReservedCodeCacheSize=64m -XX:MaxMetaspaceSize=192m}" \
   mvn -B "$JACOCO:prepare-agent" test "$JACOCO:report" -Dmaven.test.failure.ignore=true) > "$out/mvn-test.txt" 2>&1 || true
echo "wall_seconds=$((SECONDS - start))" > "$out/duration.txt"
# Only the reports written by this run (api/target may hold older ones).
rm -rf "$out/surefire-reports" "$out/jacoco"; mkdir -p "$out/surefire-reports"
find "$reports" -maxdepth 1 -type f -newer "$marker" -exec cp {} "$out/surefire-reports/" \; 2>/dev/null
[ -f "$REPO_DIR/api/target/site/jacoco/jacoco.csv" ] && [ "$REPO_DIR/api/target/site/jacoco/jacoco.csv" -nt "$marker" ] \
  && cp -r "$REPO_DIR/api/target/site/jacoco" "$out/jacoco"
for f in "$REPO_DIR"/api/hs_err_pid*.log; do [ -f "$f" ] && [ "$f" -nt "$marker" ] && mv "$f" "$out/"; done
grep -E "Tests run:|BUILD|ERROR\] Failed" "$out/mvn-test.txt" | tail -25
