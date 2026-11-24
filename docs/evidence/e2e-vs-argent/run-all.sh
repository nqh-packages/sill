#!/bin/bash
cd "$(git rev-parse --show-toplevel)"
for r in 1 2 3; do for t in e2e argent; do docs/evidence/e2e-vs-argent/bench.sh $t $r; done; done
echo ALLDONE
