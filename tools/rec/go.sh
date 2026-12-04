#!/bin/bash
# usage: go.sh <scene-name> <script.js>  -> copies frames to ./<scene-name>/
name=$1; cat lib.js "$2" > _run_$name.js
(aside repl --file _run_$name.js < /dev/null > out_$name.txt 2>&1 &)
for i in $(seq 1 170); do
  d=$(ls -td /c/Users/DESKSUB/.aside/u/0/sessions/*/artifacts/$name 2>/dev/null | head -1)
  if [ -n "$d" ] && [ -f "$d/DONE" ]; then rm -rf $name; cp -r "$d" $name; break; fi
  if grep -q "^\[error\|Error" out_$name.txt 2>/dev/null; then break; fi
  sleep 1
done
sleep 1; cat out_$name.txt | tail -40; ls $name 2>/dev/null | wc -l
