#!/bin/sh
# usage: fr_run.sh <passes> <cap seconds>  -- headless Freerouting on tmp/fr/c1.dsn -> tmp/fr/c1.ses (config/logs kept inside the workdir)
WD=$(cd "$(dirname "$0")/.." && pwd)
T=/benchmark/tools
cd $WD/tmp/fr && rm -f c1.ses
$T/jdk25/Contents/Home/bin/java -Djava.awt.headless=true -Duser.home=$WD/tmp/fr_home -Djava.io.tmpdir=$WD/tmp/fr_tmp -jar $T/freerouting-2.6.0.jar -de c1.dsn -do c1.ses -mp $1 --gui.enabled=false > $WD/logs/fr.log 2>&1 &
pid=$!; n=0
while kill -0 $pid 2>/dev/null && [ $n -lt $2 ]; do sleep 3; n=$((n+3)); done
if kill -0 $pid 2>/dev/null; then echo "TIMEOUT - killing"; kill $pid; fi
ls -la $WD/tmp/fr/c1.ses 2>&1
grep -E "pass #|completed|unrouted|Saving|WARN|ERROR" $WD/logs/fr.log | tail -${3:-14} | cut -c1-230
