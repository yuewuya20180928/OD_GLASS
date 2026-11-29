#!/usr/bin/env bash
# iss420_s8_official_anchor_arm.sh -- ★★★【ISS-420 · S8 官方锚点臂 (方案 A) · 可布通性预演臂 (零写板)】★★★
#
# ★★★★★**★这是什么 (★性质★)**★★★★** ★★★
#   ★**这是 HW/PCB/LAYOUT_FIX_SPEC.md §3 方案 A (★20 个器件钉回官方板坐标·`R_SEL_D3_P` 换位到
#   (122.30, 5.50)★) 的【第一次单变量实跑】** ★**
#   ★**主交付物**: HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md ★**
#   ★**性质**: ★**沙盒预演 · 零写板 · 零落表 · 零改闸 · 零改生成器代码** ★**
#
# ★★★★★**★唯一变量 (★单变量的字面证据★)**★★★★** ★★★
#   ★**对照臂 = `state/iss325_s8_control_v76mz_arms.sh` (2026-11-18 已交卷)** ★**
#   ★**本臂 env 与 v76mz 逐字节相同 ⇒ 唯一差别 = `PCB_PART_POS` 换成 20 个官方锚点坐标** ★**
#   ★**历史空白**: ★**盘上 53+ 个臂脚本没有一个跑过「20 个全钉回官方坐标」这条配方** ★**
#     (现有 7 个配方要么只钉 10 个 `R_SEL_*` 在左上/右上, 要么只钉 `TP_DSI_*` 在 y=8.80) ★**
#
# ★**TAG 必须带 iss420 前缀** ⇒ 链产物落 /tmp/chain_iss420_official_anchor/ ⇒ 不撞历史链 ★**
# ★**输出必须落项目盘** (★`tmp/iss420/` + `logs/iss420/`★) ⇒ ★不许落 `/tmp` (★配额坑★)★
#
# ★★★★★**★沙盒纪律 (★硬红线★)**★★★★** ★★★
#   ① ★**官方板 `HW/PCB/demo_mainboard.kicad_pcb` 一个字节都不许动** ★
#     ⇒ PCB_OUT = $PROJ/tmp/iss420/iss420_official_anchor_R.kicad_pcb ★
#   ② ★**绝不许设 `PCB_ALLOW_OFFICIAL=1`** (★它会覆盖 `HW/PCB/PCB_NETLIST_FILL.txt`★)
#     ⇒ ★**同理 PCB_REPORT 必须指向沙盒目录** ★
#   ③ ★**收工前 md5sum 官方板 + 三个表 ⇒ 与开工前逐字相同** ★
set -u
PROJ=/home/yuewuya/.openclaw/workspace/projects/smart_glasses
cd "$PROJ" || exit 1

TAG=iss420_official_anchor
SDIR="$PROJ/tmp/iss420"          # ★沙盒产物盘 (项目盘)★
EDIR="$PROJ/logs/iss420"         # ★留证盘 (项目盘)★
OUT="$SDIR/${TAG}_R.kicad_pcb"
LOG="$EDIR/01_arm_route.log"
DRC="$EDIR/02_arm_drc.json"
REPORT="$SDIR/${TAG}_REPORT.txt"
RESERVE_FILE="$PROJ/state/.lastgood/v76mg_reserve.txt"
mkdir -p "$SDIR" "$EDIR"

# ★**不许覆盖历史产物** ★
if [ -e "$OUT" ] || [ -e "$LOG" ]; then
  echo "  [${TAG}] ★已有产物/日志 ⇒ 不覆盖 (铁律) ⇒ 跳过"
  exit 0
fi
[ -f "$RESERVE_FILE" ] || { echo "❌ 没有 v76mg 的预留串 ⇒ 收工"; exit 3; }
RESERVE=$(cat "$RESERVE_FILE")

# ★★★★**★本臂的 20 个钉位 (★零手抄★: 由本机现读官方板 md5 611b869e 得到)★**★★★★
#   ★**19 个 = 官方板实测坐标逐字** ★
#   ★**1 个 = `R_SEL_D3_P` 换位到 (122.30, 5.50)** (★LAYOUT_FIX_SPEC.md §3 方案 A★)
PP="R_SEL_D0_N:78.90,5.50;R_SEL_D0_P:83.70,5.50;R_SEL_D1_N:88.50,5.50;R_SEL_D1_P:93.30,5.50"
PP="$PP;R_SEL_CK_N:98.10,5.50;R_SEL_CK_P:102.90,5.50;R_SEL_D2_N:107.70,5.50;R_SEL_D2_P:112.50,5.50"
PP="$PP;R_SEL_D3_N:117.30,5.50;R_SEL_D3_P:122.30,5.50"
PP="$PP;TP_DSI_D0_N:75.70,5.50;TP_DSI_D0_P:87.50,79.70;TP_DSI_D1_N:91.90,79.70;TP_DSI_D1_P:96.30,79.70"
PP="$PP;TP_DSI_CK_N:78.70,79.70;TP_DSI_CK_P:83.10,79.70;TP_DSI_D2_N:100.70,79.70;TP_DSI_D2_P:105.10,79.70"
PP="$PP;TP_DSI_D3_N:120.50,5.50;TP_DSI_D3_P:75.70,9.50"

echo "=== ISS-420 S8 官方锚点臂 (方案 A · 20 个钉位) · 对照臂 = iss325_s8_control_v76mz_arms.sh ==="
echo "  ✓ 预留串 md5 = $(md5sum "$RESERVE_FILE" | awk '{print $1}') (★只读复用·不许覆盖★)"
echo "  ✓ 工具指纹 gen_pcb_netlist_board.py sha256 = $(sha256sum state/gen_pcb_netlist_board.py | cut -c1-16)"
echo "  ✓ 工具指纹 gen_pcb_routing.py sha256       = $(sha256sum state/gen_pcb_routing.py | cut -c1-16)"
echo "  ✓ 工具指纹 replay_patch_chain.sh sha256     = $(sha256sum state/replay_patch_chain.sh | cut -c1-16)"
echo "  ✓ 工具指纹 compare_arm_official.py sha256   = $(sha256sum state/compare_arm_official.py | cut -c1-16)"

# ★★env 快照落盘 (交卷要用) ★★
{
  echo "# ISS-420 官方锚点臂 env 快照 (★生成时刻 $(date '+%F %T')★)"
  echo "# ★★对照臂 = state/iss325_s8_control_v76mz_arms.sh (★env 逐位相同·唯一变量 = PCB_PART_POS 换成 20 个官方锚点★)★★"
  echo "# ★★全部输出落项目盘 tmp/iss420/ + logs/iss420/ ⇒ 零写板★"
  echo "PCB_LAYERS=8"
  echo "PCB_ABUDGET_MULT=6"
  echo "PCB_HALO_MARGIN=0.0625"
  echo "PCB_BOARD_W=160"
  echo "PCB_BOARD_H=100"
  echo "PCB_AREA_BOT=5,58,70,97"
  echo "PCB_AREA_TOP=78,5,120,36"
  echo "PCB_AREA_RES=78,38,157,97"
  echo "PCB_PIN_CONN_CAM=1"
  echo "PCB_SKIP_PAD_CELLS=1"
  echo "PCB_PAIR_ESCAPE_EXEMPT=1"
  echo "PCB_PAIR_EXEMPT_R=0.0"
  echo "PCB_GND_FIRST=1"
  echo "PCB_VIA_HALO_MARGIN=0.0"
  echo "PCB_CONN_GND_ESCAPE=CONN_CAM:4.0"
  echo "PCB_KEEPOUT=24.0,56.1,35.6,59.6"
  echo "PCB_PART_POS=$PP"
  echo "PCB_PAIR_BEFORE_PWR=1"
  echo "PCB_PRIORITY_NETS=FSIN_OUT;LIGHT_5V;LIGHT_3V3;I2C_A_SCL;I2C_A_SDA;I2C_B_SCL;I2C_B_SDA;LED_G;LED_G_D;KEY_CAM;JTAG_TDI;SPI_SCLK_BOOT;SPI_MOSI_BOOT;SPI_MISO_BOOT;UART_RX;USB_CC2;BAT_DET;ID_DETECT_0;ID_DETECT_1;JTAG_TDO;JTAG_TMS;UART_TX;LED_B_D"
  echo "PCB_W_MIN=0.15"
  echo "PCB_VIA_HALO_CENTER=1"
  echo "PCB_MERGE_FIX=1"
  echo "PCB_ESC_ROWNORM=2"
  echo "PCB_ROUTE_RESERVE=<state/.lastgood/v76mg_reserve.txt 整串·md5 $(md5sum "$RESERVE_FILE" | awk '{print $1}')>"
  echo "PCB_PRIO_SPAN_SORT=1"
  echo "PCB_MEANDER_EDGE=1"
  echo "PCB_GRID=0.125"
  echo "PCB_OUT=$OUT"
  echo "PCB_REPORT=$REPORT"
  echo "PCB_ALLOW_OFFICIAL=<<★绝不许设·本臂不设★>>"
  echo "# ★链级: PCB_CHAIN_LOOSE_MARGIN=0.03125 (★与 v76mz / iss325 同配方★)"
} > "$EDIR/03_arm_env_snapshot.txt"

# ★★【★唯一变量 = PCB_PART_POS = 20 个官方锚点 (方案 A)★】★★
env PCB_LAYERS=8 PCB_ABUDGET_MULT=6 PCB_HALO_MARGIN=0.0625 \
    PCB_BOARD_W=160 PCB_BOARD_H=100 \
    PCB_AREA_BOT=5,58,70,97 PCB_AREA_TOP=78,5,120,36 PCB_AREA_RES=78,38,157,97 \
    PCB_PIN_CONN_CAM=1 PCB_SKIP_PAD_CELLS=1 PCB_PAIR_ESCAPE_EXEMPT=1 \
    PCB_PAIR_EXEMPT_R=0.0 \
    PCB_GND_FIRST=1 PCB_VIA_HALO_MARGIN=0.0 PCB_CONN_GND_ESCAPE=CONN_CAM:4.0 \
    PCB_KEEPOUT=24.0,56.1,35.6,59.6 \
    PCB_PART_POS="$PP" \
    PCB_PAIR_BEFORE_PWR=1 PCB_PRIORITY_NETS="FSIN_OUT;LIGHT_5V;LIGHT_3V3;I2C_A_SCL;I2C_A_SDA;I2C_B_SCL;I2C_B_SDA;LED_G;LED_G_D;KEY_CAM;JTAG_TDI;SPI_SCLK_BOOT;SPI_MOSI_BOOT;SPI_MISO_BOOT;UART_RX;USB_CC2;BAT_DET;ID_DETECT_0;ID_DETECT_1;JTAG_TDO;JTAG_TMS;UART_TX;LED_B_D" PCB_W_MIN=0.15 \
    PCB_VIA_HALO_CENTER=1 PCB_MERGE_FIX=1 PCB_ESC_ROWNORM=2 \
    PCB_ROUTE_RESERVE="$RESERVE" PCB_PRIO_SPAN_SORT=1 \
    PCB_MEANDER_EDGE=1 \
    PCB_GRID=0.125 \
    PCB_OUT="$OUT" \
    PCB_REPORT="$REPORT" \
    timeout 21600 bash state/pcbnew_py.sh state/gen_pcb_netlist_board.py \
    > "$LOG" 2>&1
echo "EXIT=$?" >> "$LOG"
echo "  [${TAG}] 路由器 EXIT 记录完毕 (见 $LOG)"
[ -f "$OUT" ] || { echo "❌ 没出板 ⇒ 收工 (★如实记录·不许硬凑★)"; exit 2; }

# ★★工程文件必须同名拷过来 (★铁律: 板旁必须有 .kicad_pro⇒ 否则规则回落默认 0.20⇒ 0.15mm 走线全成假违规★)★★
cp -f "$PROJ/HW/PCB/demo_mainboard.kicad_pro" "${OUT%.kicad_pcb}.kicad_pro"
cp -f "$PROJ/HW/PCB/demo_mainboard.kicad_prl" "${OUT%.kicad_pcb}.kicad_prl"

echo "── 板规则 min track width → 0.15 ──"
bash state/pcbnew_py.sh - "$OUT" <<'PY'
import pcbnew, sys
p = sys.argv[1]
b = pcbnew.LoadBoard(p)
if b is None:
    print("  ❌ 板读不出来"); raise SystemExit(1)
b.GetDesignSettings().m_TrackMinWidth = int(0.15 * 1e6)
b.Save(p)
print("  ✓ min track width → 0.15 :", p)
PY

echo "── fresh DRC (裸板) ──"
bash state/kicad.sh pcb drc --output "$DRC" --severity-error --severity-warning --format json "$OUT" >/dev/null 2>&1
python3 - "$DRC" <<'PY'
import json, sys, collections
d = json.load(open(sys.argv[1], encoding="utf-8"))
v = d.get("violations") or []
print("  裸板: 违规=%d · unc=%d · %s" % (len(v), len(d.get("unconnected_items") or []),
      dict(collections.Counter(x.get("type") for x in v).most_common(6))))
PY

echo "── 套链 (★loose 步 margin 0.03125 ⇒ ★与 v76mz 同配方★) ──"
echo "   ★注意: 既有链脚本把 WORK 写死成 /tmp/chain_\${TAG} (★不可改★) ⇒ 跑完拷回项目盘★"
PCB_CHAIN_LOOSE_MARGIN=0.03125 bash state/replay_patch_chain.sh "$OUT" "$TAG"
echo "  链 rc=$?"
FINAL=/tmp/chain_${TAG}/final_chain.kicad_pcb
if [ -f "$FINAL" ]; then
  echo "── ★★边际净距修复 (★零风险·把 DRC 违规清零★) ──"
  bash state/clrfix_iter.sh "$FINAL" "${FINAL}.drc.json" --max 5 --tag "$TAG"
  echo "── ★拷链产物回项目盘 (★留证不许只留 /tmp★) ──"
  mkdir -p "$SDIR/chain"
  cp -f "$FINAL" "$SDIR/chain/final_chain.kicad_pcb"
  [ -f "${FINAL}.drc.json" ] && cp -f "${FINAL}.drc.json" "$SDIR/chain/final_chain.kicad_pcb.drc.json"
  [ -f "/tmp/chain_${TAG}/chain.log" ] && cp -f "/tmp/chain_${TAG}/chain.log" "$EDIR/04_chain.log"
  echo "  ✓ 链产物 → $SDIR/chain/"
fi
echo "=== ISS-420 官方锚点臂 全流程结束 $(date '+%F %T') ==="
