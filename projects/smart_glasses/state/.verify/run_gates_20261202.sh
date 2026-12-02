#!/bin/bash
# 用法: bash state/.verify/run_gates_20261202.sh <标签>
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
TAG="$1"
OUT="state/.verify/gates_${TAG}.txt"
: > "$OUT"
run() {
  local name="$1"; shift
  echo "===== $name =====" >> "$OUT"
  "$@" > /home/yuewuya/.openclaw/workspace/projects/smart_glasses/state/.verify/_tmp_out.txt 2>&1
  rc=$?
  echo "rc=$rc" >> "$OUT"
  tail -n 12 state/.verify/_tmp_out.txt >> "$OUT"
  echo "" >> "$OUT"
}
run merge        python3 state/merge.py
run gate_check   python3 state/gate_check.py
run issue_check  python3 state/issue_check.py
run stage_gate   python3 state/check_stage_g1a.py
run daily_check  python3 state/daily_check.py
run onepager_closure python3 state/check_boss_decision_onepager_closure.py
run seat_caliber python3 MECH/check_onepass_seat_caliber_decision.py
run advance      python3 state/advance.py --json
echo "--- board fp ---" >> "$OUT"
md5sum HW/PCB/demo_mainboard.kicad_pcb >> "$OUT"
stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb >> "$OUT"
echo "WROTE $OUT"
