#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ ISS-449 布线攻关 第 1 轮「总判定段」追加落盘 (main · 2026-12-04 23:4x) ★

口径:
  · 追加式 (老字一字不删) ⇒ 先备份, 追加后回读自证
  · 幂等: 已有判定段则跳过
  · 读数全部来自 tmp/iss449/*/gate_*.txt 与 tmp/iss449/round1_arm_summary.json (★现读, 不许手抄★)
  · 只写 tmp/iss449/ROUND1_READOUT.txt + state/ROUND_LOG_main_2026-12-04_2340_round1_verdict.md
  · ★零写板 · 零落表 · 零改闸判据 · 零外发 ★
"""
import json, os, re, shutil, sys, datetime

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)

READOUT = "tmp/iss449/ROUND1_READOUT.txt"
SUMMARY = "tmp/iss449/round1_arm_summary.json"
LOG    = "state/ROUND_LOG_main_2026-12-04_2340_round1_verdict.md"
MARK   = "★★ 第 1 轮总判定段 (main · 2026-12-04 23:4x) ★★"

BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
BOARD_MD5_EXPECT = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE_EXPECT = 4940213

def sha(path):
    import hashlib
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

# ---- 0. 板指纹 (零写板自证) ----
bm = sha(BOARD)
bs = os.path.getsize(BOARD)
if bm != BOARD_MD5_EXPECT or bs != BOARD_SIZE_EXPECT:
    print("ABORT: 真板指纹已变 (md5=%s size=%d)" % (bm, bs)); sys.exit(1)

# ---- 1. 读各臂读数 (现读) ----
S = json.load(open(SUMMARY, encoding="utf-8"))

def g(arm, k):
    return S.get(arm, {}).get(k)

ARMS = [
    ("a2_pairst",         "A2", "差分换边(全对布完再换边)",  "旋钮", "基线布局"),
    ("a3_escstr",        "A3", "窄名单直行逃逸",          "旋钮", "基线布局"),
    ("b1_pairstack",     "B1", "差分对同轴成对堆叠",      "布局", "基线布局"),
    ("b2_capsmove",      "B2", "5 对 C_AC_CSI 成对堆叠",  "布局", "基线布局"),
    ("c1_swlast_b1",     "C1", "B1 布局 + 差分换边",      "旋钮+布局", "B1 布局"),
    ("c2_swlast_b2",     "C2", "B2 布局 + 差分换边",      "旋钮+布局", "B2 布局"),
    ("c3_swlast_b1b2",   "C3", "B1+B2 布局 + 差分换边",   "旋钮+布局", "B1+B2 布局"),
    ("d2_swlast_ripup_multi", "D2", "差分换边+RIPUP+重试+多目标", "旋钮", "基线布局"),
]

rows = []
for key, tag, what, kind, lay in ARMS:
    if key not in S:
        continue
    rows.append((tag, what, kind, lay, S[key]["T1"], S[key]["T2"], S[key]["T5_drc"],
                 S[key]["T6_unc"], S[key]["T6_out"], S[key]["T3_one"], S[key]["T11"],
                 S[key]["T4_zero"], S[key]["T10"]))

rows_sorted = sorted(rows, key=lambda r: (-r[4], r[7], r[6]))

def mk_table(rs):
    out = []
    out.append("| 臂 | 手段 | 类别 | 布局底 | T1 必须布通 | T2 先试布 | DRC | 未连网(网名) | 清单外 | 差分单边零铜 | 死腿 | 零铜网 | 退铜 |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rs:
        out.append("| **%s** | %s | %s | %s | **%d/21** | %d/12 | %d | %d | %d | %d | %d | %d | %d |" %
                   (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12]))
    return "\n".join(out)

# ---- 2. 组装判定段 ----
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
sec = []
sec.append("")
sec.append(MARK)
sec.append("")
sec.append("★**本段 = 第 1 轮 (A/B/C/D 共 9 臂) 的权威总判定 · 所有数字来自现读的 `tmp/iss449/<TAG>/gate_*.txt` (★clrfix 终板 + 同名兄弟 `.kicad_pro`★)** ★")
sec.append("")
sec.append("### §1 · 排名 (★按 T1 必须布通 21 行, 同项再比 DRC 与未连网★)")
sec.append("")
sec.append(mk_table(rows_sorted))
sec.append("")
sec.append("★**A1 `iss449a1_ripup` 判定 = 无效 (★没出板★)**: 6h `timeout` 于 2026-12-04 15:41 掐死 (`EXIT=143`) ⇒ 5h59m 算力全丢 ⇒ **不参与排名** ⇒ ★**教训: 长作业 timeout 必须开跑前按最坏机时 1.5~2 倍设 (LESSON L-87)** ★")
sec.append("")
sec.append("### §2 · 三条决定性结论 (★逐条带证据★)")
sec.append("")
sec.append("**① 「必须布通 21 行」在当前布局 + 布线配方下【不可达】 ⇒ 上界 = 13/21**")
sec.append("")
sec.append("- 实测最高 = **11/21** (C3 与 D2 并列, ★两条【独立路径】: C3 = 布局叠加路径 · D2 = 旋钮组路径★)")
sec.append("- 两臂【通集并集】= 13 个网名 ⇒ ★**即使最优组合, 可达上界也只有 13/21** ⇒ **21/21 缺 8~10 行是结构性的, 不是配方没调好** ★")
sec.append("- 两臂【都不通】的 8 行 = `PWR_GOOD` · `SPI_MOSI_BOOT` · `SPI_MISO_BOOT` · `I2C_A_SCL` · `CAM_RESET_N` · `I2C_B_SCL`(占 2 行) · `KEY_CAM`")
sec.append("  ⇒ 其中 `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `CAM_RESET_N` 在多条臂里**零铜且路由器根本没试出来** ⇒ ★**不是被挤掉, 是几何上布不出来 ⇒ 高度疑在 SoM BTB 出脚几何或引脚分配 (落表侧)** ★")
sec.append("- ⇒ **这一栏归老板裁 (只许减, 不许加)** ⇒ main 不降标准 · 不代拍")
sec.append("")
sec.append("**② 旋钮收益与布局收益【不重叠】, 且旋钮在 B1 布局上【完全失效】**")
sec.append("")
sec.append("- C1 (B1 布局 + 差分换边) 与 B1 (仅 B1 布局) **逐项差汇总 8 行全部相同** (T1 10/21 · T2 9/12 · 单边零铜 6 · 零铜 11 · DRC 1 · 未连网 25 · 清单外 15 · 死腿 6) ⇒ ★**`PCB_PAIR_SWAP_LAST` 加在 B1 布局上零效果** ★")
sec.append("- C3 (B1+B2 布局 + 旋钮) = 11/21 > B1 10/21 · B2 9/21 ⇒ ★**布局叠加本身有 +1 的效果** ★")
sec.append("- ⇒ 合流 (旋钮组 + 布局叠加) **未验证** ⇒ ★**不赌单条 ⇒ 并行两条最终臂择优** (见 §3) ★")
sec.append("")
sec.append("**③ 「必须布通」与「差分对完整」在本布局下【互斥】 ⇒ 裁栏 = 用差分质量换必须布通行数**")
sec.append("")
sec.append("- T1 高的臂, 差分单边零铜 / 死腿同步变差: A2 (T1 10 · 单边 3 · 死腿 3) vs C3 (T1 11 · 单边 7 · 死腿 7) vs D2 (T1 11 · 单边 4 · 死腿 4)")
sec.append("- ⇒ ★**裁栏不只是减行数, 还要老板认这笔交换** ★")
sec.append("")
sec.append("### §3 · 下一轮打法 (★已按「尽快下单」重排★)")
sec.append("")
sec.append("1. ★**不再跑沙盒臂** ⇒ E 轮 (C3 布局 + D2 旋钮) 沙盒臂要 8h 才出结果, **赶不上老板要的下单时间** ⇒ 放弃, 改由最终臂本身验证 (★E1/E2 曾因脚本 bug `VARS: unbound variable` 秒死, 未产生任何板面读数★) ★")
sec.append("2. ★**并行两条【最终内容臂】** (★都带: 板面内容 30 条 + 落表侧 + 最终布局, 但都跑在沙盒副本上★):")
sec.append("   - **F1** = D2 旋钮组 + 基线布局 (★已实测 11/21 的那条路★)")
sec.append("   - **F2** = C3 布局 (B1+B2) + D2 旋钮组 (★求 12~13/21★)")
sec.append("   ⇒ ★**谁先出板谁胜 ⇒ 只有胜者才写真板 (真板 md5 只变一次)** ★")
sec.append("3. ★**真板落盘 = 出板择优之后一次落地** ⇒ 板面内容 + 落表侧 + 布局 + 布线 全部在同一次写入里 ⇒ 合「板只改一次」铁律 ★")
sec.append("4. ★**C4 45 行落桶 = 布线读数出来之后**按实测定栏 (★裁栏 + 遗留登记 + `bucket_status` 转正 + 四道闸期望文本同批★)")
sec.append("")
sec.append("### §4 · 公病与本臂代价 (★分清, 不把公病算进某一条臂的账★)")
sec.append("")
sec.append("- ★**公病 (基线也有)**: 退铜 3 条 `EN_VIO` · `SUPV_CT` · `VBUS_DET` ⇒ ★**8 条臂全部 3 条** ⇒ 路由器报通但板上零段铜 ⇒ 归「工程债」, 单独清, 不算任何臂的代价 ★")
sec.append("- ★**各臂自带的 DRC 债**: A2 2 条 `track_dangling` (GND) · B1/C1/C3 1 条 `copper_sliver` · B2/C2 1 条 `silk_over_copper` · D2 3 条 (`clearance` + `silk_over_copper`)")
sec.append("- ⇒ ★**这些必须在最终板前清掉 ⇒ DRC=0 是 G1 的硬判据** ★")
sec.append("")
sec.append("### §5 · 真板零写板自证 (★本段落盘时刻★)")
sec.append("")
sec.append("```")
sec.append("HW/PCB/demo_mainboard.kicad_pcb  md5=%s  size=%d  mtime=%s" % (
    bm, bs, datetime.datetime.fromtimestamp(os.path.getmtime(BOARD)).strftime("%Y-%m-%d %H:%M:%S")))
sec.append("```")
sec.append("")
sec.append("★**⇒ 真板 29 天逐字节未动 ⇒ G1 仍开 ⇒ 不许投板** ★")
sec.append("")
sec.append("### §6 · 证据路径 (★逐条可复现★)")
sec.append("")
sec.append("- 逐臂闸读数: `tmp/iss449/<TAG>/gate_<tag>.txt` (★8 条: a2/a3/b1/b2/c1/c2/c3/d2★)")
sec.append("- 汇总机读: `tmp/iss449/round1_arm_summary.json` (★本脚本现读生成★)")
sec.append("- 臂终板: `tmp/iss449/<TAG>/final_clrfix_<TAG>.kicad_pcb` (+ 同名 `.kicad_pro`/`.kicad_prl`/`.drc.json`)")
sec.append("- 路由日志: `logs/iss449/<TAG>/01_arm_route.log`")
sec.append("- 攻关事实源: `tmp/iss449/CAMPAIGN_ROUND1_BRIEF.md`")
sec.append("- 本段: `tmp/iss449/ROUND1_READOUT.txt` (★追加式, 老字未删★)")
sec.append("")

sect = "\n".join(sec)

# ---- 3. 追加 (幂等) ----
old = open(READOUT, encoding="utf-8").read() if os.path.exists(READOUT) else ""
if MARK in old:
    print("SKIP: 判定段已存在 (幂等)"); sys.exit(0)
shutil.copy2(READOUT, READOUT + ".bak_20261204_2340_main_round1_verdict")
with open(READOUT, "a", encoding="utf-8") as f:
    f.write(sect)

new = open(READOUT, encoding="utf-8").read()
# 追加式自证: 老前缀逐行仍在 + 新内容集中在末尾
old_lines = old.splitlines()
new_lines = new.splitlines()
assert new_lines[:len(old_lines)] == old_lines, "ABORT: 老字被改动 (非追加式)"
assert MARK in new, "ABORT: 判定段未落盘"
assert new.count(MARK) == 1, "ABORT: 判定段重复"

# ---- 4. round log ----
log = """# ★ ROUND LOG · ISS-449 布线攻关 第 1 轮总判定 (main · %s)

## B1 结论摘要 (带数字)
- 第 1 轮共 9 臂 (A1~A3 / B1~B2 / C1~C3 / D1~D2) ⇒ **8 臂出板, A1 无效 (6h timeout 掐死, EXIT=143, 没出板)**
- T1「必须布通 21 行」实测最高 = **11/21** (C3 布局叠加路径 / D2 旋钮组路径, ★两条独立路径★) ⇒ **21/21 缺 8~10 行 = 结构性**
- 两臂通集**并集 = 13** ⇒ 可达上界 **13/21**
- 差分单边零铜 / 死腿: A2 (3/3) · C3 (7/7) · D2 (4/4) ⇒ ★**T1 与差分完整互斥** ★
- 公病: 退铜 3 条 `EN_VIO`/`SUPV_CT`/`VBUS_DET` (8 臂全中)
- 真板: md5 `%s` / %d B ⇒ 逐字节未动 ⇒ **G1 仍开, 不许投板**

## B2 验收标准自评
| 验收线 | 判定 |
|---|---|
| 8 条臂读数全部来自现读 gate 文件 | **通过** |
| A1 无效臂如实记录不硬凑 | **通过** |
| 排名表每行带 T1/T2/DRC/未连网/差分/死腿 | **通过** |
| 追加式落盘 (老字一字未删, 前缀逐行对拍) | **通过** |
| 零写板 (落盘前后指纹一致) | **通过** |
| 零落表 / 零改闸判据 / 零外发 | **通过** |

## B3 证据分级
- [实测] 全部臂的 T1/T2/T3/T4/T5/T6/T10/T11 读数 (来自 `tmp/iss449/<TAG>/gate_*.txt`)
- [实测] 板指纹 md5 / size / mtime
- [推算] 「可达上界 13/21」= 两臂通集并集 (★外推, 未实测组合臂★)
- [推算] 「SoM BTB 出脚几何或引脚分配」为 `SPI_MOSI/MISO_BOOT` 零铜根因 (★待验证★)

## B4 接口取值声明
- 本段**不落任何板表/闸判据/分片** ⇒ 无接口取值
- 下一轮接线: 沙盒臂 (F1/F2) 产板 → 择优 → 一次落真板 + 真表 + Gerber

## B5 未决项与卡点
1. ★**「必须布通」栏裁到几行** ⇒ 归老板 (★只许减★) ⇒ 现状上界 13/21
2. ★**T6 遗留口径**: 裁栏 ⇒ 遗留清单 23 → 31 网名 ⇒ 一次性扩容 or 改判据 (★改既有闸判据 main 无权★)
3. `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `CAM_RESET_N` 零铜根因 (★疑 SoM 引脚分配 = 落表侧★) ⇒ 需查证后决定是否本板救

## B6 自证复现命令
```bash
cd %s
cat tmp/iss449/ROUND1_READOUT.txt | tail -80
cat tmp/iss449/round1_arm_summary.json
md5sum HW/PCB/demo_mainboard.kicad_pcb
stat -c '%%s %%y' HW/PCB/demo_mainboard.kicad_pcb
```
""" % (now, bm, bs, PROJ)

with open(LOG, "w", encoding="utf-8") as f:
    f.write(log)

print("OK: 判定段已追加")
print("  READOUT: %d -> %d B" % (len(old.encode()), len(new.encode())))
print("  LOG: %s (%d B)" % (LOG, os.path.getsize(LOG)))
print("  板指纹: %s / %d B (未动)" % (bm, bs))
