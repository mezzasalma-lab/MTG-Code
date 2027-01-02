#!/bin/bash
SP=/tmp/claude-0/s/116410532163/scratchpad
for k in m1 m2 m3; do
  mkdir -p $SP/spellrun_meg/$k && rm -f $SP/spellrun_meg/$k/DONE $SP/spellrun_meg/$k/progress.txt
  node $SP/spellscripts/run500c.js $SP/spellrun_meg/$k $SP/megatron_import_plain.txt > $SP/spellrun_meg/$k/stdout.txt 2>&1
done
echo finished > $SP/spellrun_meg/meg_done.txt
