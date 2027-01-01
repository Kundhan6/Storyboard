#!/bin/bash
# t2.sh ID f1 f2 ... : fresh small tests of one shot, two at a time, stacked to out/a.jpg
cd /tmp/claude-0/s/470096366369/scratchpad; id=$1; shift; for f in $*; do rm -f test/$id/$(printf %04d $f).*; done
set -- $*; A=""; B=""; i=0; for f in $*; do if [ $((i%2)) = 0 ]; then A="$A $f"; else B="$B $f"; fi; i=$((i+1)); done
J=("$id$A"); [ -n "$B" ] && J+=("$id$B"); src/t.sh "${J[@]}"; W=${W:-1280} src/st.sh "$id $*"
