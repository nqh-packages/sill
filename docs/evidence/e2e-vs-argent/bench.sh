#!/bin/bash
# usage: bench.sh <e2e|argent> <rep>   (needs /tmp/arena-c1-udids: "<ipad> <phone>")
# One timed repeat of a tool's whole suite: iPad phase, then iPhone phase, each on a freshly booted simulator.
set -u
TOOL=$1; REP=$2
ROOT=$(git rev-parse --show-toplevel)
L=$ROOT/docs/evidence/e2e-vs-argent/logs; mkdir -p $L
read IPAD PHONE < /tmp/arena-c1-udids
export SILL_E2E_IPAD="arena-c1 iPad" SILL_E2E_PHONE="arena-c1 iPhone"
now(){ python3 -c 'import time;print(round(time.time(),2))'; }
waitload(){ for i in $(seq 1 12); do l=$(sysctl -n vm.loadavg | awk '{print $2}'); [ "${l%.*}" -le 12 ] && break; sleep 20; done; echo "load1_at_start=$(sysctl -n vm.loadavg | awk '{print $2}') waited_polls=$i"; }
down(){ xcrun simctl shutdown $IPAD 2>/dev/null; xcrun simctl shutdown $PHONE 2>/dev/null; sleep 3; }
P=$L/$TOOL-$REP
down
{ echo "tool=$TOOL rep=$REP date=$(date -u +%FT%TZ)"; waitload; } | tee $P.meta
T0=$(now)
if [ $TOOL = e2e ]; then
  cd $ROOT/Tests/e2e
  a=$(now); pnpm exec e2e run --target ipad --tag ipad > $P-ipad.log 2>&1; ra=$?; b=$(now)
  xcrun simctl shutdown $IPAD; sleep 2
  pnpm exec e2e run --target phone --tag phone > $P-phone.log 2>&1; rb=$?; c=$(now)
  xcrun simctl shutdown $PHONE
else
  cd $ROOT
  a=$(now); argent run boot-device --udid $IPAD > /dev/null 2>&1; xcrun simctl bootstatus $IPAD -b >/dev/null 2>&1; a2=$(now)
  argent e2e run Tests/argent/ipad --device $IPAD --json > $P-ipad.json 2> $P-ipad.err; ra=$?; b=$(now)
  xcrun simctl shutdown $IPAD; sleep 2
  argent run boot-device --udid $PHONE > /dev/null 2>&1; xcrun simctl bootstatus $PHONE -b >/dev/null 2>&1; b2=$(now)
  argent e2e run Tests/argent/phone --device $PHONE --json > $P-phone.json 2> $P-phone.err; rb=$?; c=$(now)
  xcrun simctl shutdown $PHONE
  echo "ipad_boot_s=$(python3 -c "print(round($a2-$a,1))") phone_boot_s=$(python3 -c "print(round($b2-$b-0,1))")" | tee -a $P.meta
fi
echo "ipad_phase_s=$(python3 -c "print(round($b-$a,1))") phone_phase_s=$(python3 -c "print(round($c-$b,1))") total_s=$(python3 -c "print(round($c-$T0,1))") rc_ipad=$ra rc_phone=$rb" | tee -a $P.meta
