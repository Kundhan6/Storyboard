#!/bin/bash
# full.sh ID... : full-size plates and finished frames, four shots at a time, skips what exists
cd /tmp/claude-0/s/470096366369/scratchpad; mkdir -p log; export NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
one(){ id=$1; [ -n "$NOPLATE" ] || venv/bin/python src/render.py $id --thr 1 >>log/$id.txt 2>&1; venv/bin/python src/comp.py $id >>log/$id.txt 2>&1; echo "$(date +%H:%M) $id $(ls frames/$id 2>/dev/null | wc -l)" >>log/all.txt; }
export -f one; printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'one {}'
