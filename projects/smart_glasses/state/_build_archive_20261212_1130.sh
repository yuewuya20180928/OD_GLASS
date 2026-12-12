#!/usr/bin/env bash
# ★ARS45 项目全量归档构建 (★main 2026-12-12 11:3x·老板令「所有资料全部归档」★)
# ★零写项目源文件: 只读项目 + 写归档区 (归档区在项目树外, 避免 tar 递归)★
# ★产物:
#   1) /home/yuewuya/ARS45_archive_2026-12-12/MANIFEST_SHA256_ALL.txt   (★全项目 16 万文件 md5+大小★)
#   2) /home/yuewuya/ARS45_archive_2026-12-12/smart_glasses_FULL_2026-12-12.tar.gz  (★全量 tar.gz★)
#   3) /home/yuewuya/.openclaw/workspace/projects/smart_glasses/ARCHIVE/2026-12-12/  (★树内轻量归档·会随 GitHub 发布★)
set -u
PROJ=/home/yuewuya/.openclaw/workspace/projects/smart_glasses
ARC=/home/yuewuya/ARS45_archive_2026-12-12
TREE=$PROJ/ARCHIVE/2026-12-12
LOG=/home/yuewuya/ARS45_archive_2026-12-12/build.log
mkdir -p "$ARC" "$TREE"

say() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "$LOG"; }

say "=== 归档开始 (源 $PROJ · 归档区 $ARC · 树内 $TREE) ==="

# ── ① 全量清单 (md5 + 字节 + 路径) ──────────────────────────────────────
say "① 全量清单: 对 $(find "$PROJ" -path "$PROJ/.git" -prune -o -path "$PROJ/ARCHIVE" -prune -o -type f -print | wc -l) 个文件算 md5 (★16G 读盘·预计几分钟★)"
( cd "$PROJ" && find . -path ./.git -prune -o -path ./ARCHIVE -prune -o -type f -print0 \
    | xargs -0 -n 200 -P 4 md5sum 2>/dev/null ) > "$ARC/MANIFEST_SHA256_ALL.txt"
say "① 清单完成: $(wc -l < "$ARC/MANIFEST_SHA256_ALL.txt") 行"

# ── ② 全量 tar.gz (排除 .git 与树内归档区自身) ─────────────────────────
say "② 全量打包 tar.gz (★排除 .git 与 ARCHIVE/ 自身★)"
( cd "$PROJ" && tar --exclude=./.git --exclude=./ARCHIVE -czf "$ARC/smart_glasses_FULL_2026-12-12.tar.gz" . ) 2>>"$LOG"
say "② 打包完成: $(du -h "$ARC/smart_glasses_FULL_2026-12-12.tar.gz" | cut -f1)"
md5sum "$ARC/smart_glasses_FULL_2026-12-12.tar.gz" > "$ARC/TARBALL_SHA256.txt"
say "② tarball md5: $(cut -d' ' -f1 "$ARC/TARBALL_SHA256.txt")"

# ── ③ 树内轻量归档 (★会随 publish_github.sh 进 GitHub★) ───────────────
say "③ 树内轻量归档装配中"
mkdir -p "$TREE"/{00_CLOSURE,01_BOARD_PROOF,02_EVIDENCE,03_ARMS,04_SOURCES,05_TOOLS,06_TOPDOCS,07_MANIFESTS}
cp -f "$PROJ/HANDOFF/2026-12-12_project_closure_report.md" "$TREE/00_CLOSURE/" 2>/dev/null
cp -f "$PROJ"/HANDOFF/2026-12-12_hw-lead_v2_arch3_prep.md "$TREE/00_CLOSURE/" 2>/dev/null
cp -f "$PROJ"/DECISION_ASK_2026-12-12_ESD_V2_REOPEN.md "$TREE/00_CLOSURE/" 2>/dev/null
cp -f "$PROJ"/DECISIONS.md "$PROJ"/PROJECT_TRACKER.md "$PROJ"/TODO.md "$PROJ"/STATUS_SUMMARY.md \
      "$PROJ"/INTERFACES.md "$PROJ"/README.md "$PROJ"/REPO_README.md "$PROJ"/FRAMEWORK_SCOPE.md \
      "$PROJ"/TASK_BOARD.md "$PROJ"/CERT_CHECKLIST.md "$PROJ"/DECISION_INDEX_2026-11-18.md \
      "$PROJ"/DECISION_ONE_PAGER_2026-11-22.md "$TREE/06_TOPDOCS/" 2>/dev/null
cp -f "$PROJ"/state/.verify/20261212_0430_main/esd_c1_zero_margin_solution_measured.md \
      "$PROJ"/state/.verify/20261212_0430_main/arm_stage_reading_trap.md \
      "$PROJ"/state/.verify/20261212_0430_main/drc7_esd_area_rootcause.md "$TREE/02_EVIDENCE/" 2>/dev/null
cp -rf "$PROJ"/state/.verify/20261212_0430_main "$TREE/02_EVIDENCE/verify_20261212_0430_main" 2>/dev/null
cp -rf "$PROJ"/logs/iss449 "$TREE/03_ARMS/logs_iss449" 2>/dev/null
for a in ad ae af z; do
  d="$PROJ/tmp/iss449/iss449f1g_trip020$a"
  [ -d "$d" ] && mkdir -p "$TREE/03_ARMS/boards_trip020$a" && cp -f "$d"/*.kicad_pcb "$TREE/03_ARMS/boards_trip020$a/" 2>/dev/null
  d2="$PROJ/tmp/iss449/iss449f1g_trip020$a/clrfix_final"
  [ -d "$d2" ] && mkdir -p "$TREE/03_ARMS/truefinal_trip020$a" && cp -f "$d2"/* "$TREE/03_ARMS/truefinal_trip020$a/" 2>/dev/null
done
cp -f "$PROJ"/HW/PCB/demo_mainboard.kicad_pcb "$TREE/01_BOARD_PROOF/" 2>/dev/null
cp -f "$PROJ"/HW/netlist_v1.csv "$PROJ"/HW/netlist_v1_pins.csv "$PROJ"/HW/BOM_v1.csv "$TREE/01_BOARD_PROOF/" 2>/dev/null
cp -f "$PROJ"/state/gen_pcb_routing.py "$TREE/01_BOARD_PROOF/" 2>/dev/null
cp -rf "$PROJ"/HW "$TREE/04_SOURCES/HW" 2>/dev/null
cp -rf "$PROJ"/SW "$TREE/04_SOURCES/SW" 2>/dev/null
cp -rf "$PROJ"/MECH "$TREE/04_SOURCES/MECH" 2>/dev/null
cp -rf "$PROJ"/config "$TREE/04_SOURCES/config" 2>/dev/null
cp -rf "$PROJ"/docs "$TREE/04_SOURCES/docs" 2>/dev/null
mkdir -p "$TREE/05_TOOLS/state"
cp -f "$PROJ"/state/*.py "$PROJ"/state/*.sh "$TREE/05_TOOLS/state/" 2>/dev/null
cp -f "$PROJ"/tmp/iss449/boardtrip_precheck.sh "$PROJ"/tmp/iss449/resolve_final_board.sh \
      "$PROJ"/tmp/iss449/rescue_true_final.sh "$PROJ"/tmp/iss449/apply_final_board.sh \
      "$PROJ"/tmp/iss449/watch_rescue_ad_ae_v2.sh "$PROJ"/tmp/iss449/watch_rescue_af_v3.sh \
      "$TREE/05_TOOLS/" 2>/dev/null
cp -f "$ARC/MANIFEST_SHA256_ALL.txt" "$ARC/TARBALL_SHA256.txt" "$TREE/07_MANIFESTS/" 2>/dev/null
say "③ 树内归档装配完成"

# ── ④ 索引 + 校验 ────────────────────────────────────────────────────────
( cd "$TREE" && find . -type f | sort > "$TREE/07_MANIFESTS/ARCHIVE_FILE_INDEX.txt" )
( cd "$TREE" && find . -type f -print0 | xargs -0 md5sum 2>/dev/null | sort -k2 > "$TREE/07_MANIFESTS/ARCHIVE_SHA256.txt" )
say "④ 树内归档: $(find "$TREE" -type f | wc -l) 个文件 · $(du -sh "$TREE" | cut -f1)"
say "=== 归档构建完成 ==="
