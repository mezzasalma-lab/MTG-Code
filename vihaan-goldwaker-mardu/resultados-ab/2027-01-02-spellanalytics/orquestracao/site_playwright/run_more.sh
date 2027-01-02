#!/bin/bash
SP=/tmp/claude-0/s/116410532163/scratchpad
for k in d1 d2 d3; do
  mkdir -p $SP/spellrun/$k && rm -f $SP/spellrun/$k/DONE $SP/spellrun/$k/progress.txt
  node $SP/spellscripts/run500c.js $SP/spellrun/$k $SP/spellscripts/vihaan_import_plain.txt > $SP/spellrun/$k/stdout.txt 2>&1
done
echo finished > $SP/spellrun/more_done.txt
