#!/bin/bash
# t.sh "01 45" "02 24" ... : half-size test frames in parallel, stacked to out/a.png
cd /tmp/claude-0/s/470096366369/scratchpad; L=""; SC=${SC:-.5}
for j in "$@"; do set -- $j; id=$1; shift; (venv/bin/python src/render.py $id --f $* --test --scale $SC --spp ${SPP:-10} --thr 1 2>&1 | grep 'Error\|line ' | grep -v 'CUEW\|no attribute .build'; venv/bin/python src/comp.py $id --test --f $* 2>&1 | tail -3) & done; wait
