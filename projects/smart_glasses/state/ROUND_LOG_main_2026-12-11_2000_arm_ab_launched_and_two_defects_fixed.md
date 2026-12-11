# ROUND_LOG · main (webchat) · 2026-12-11 04:3x~20:0x · 复核臂 r/z/aa + 修两处缺陷 + 起臂 ab

> ★**触发**: 老板问「当前任务进展如何？原理图和PCB图画得怎么样了」· 中间插入 hw-lead CONN_CAM 取证交卷 (子会话 cont1) ★
> ★**方法**: 一切结论用本机实读 (板三证 / 闸实跑 / pcbnew 逐脚净距 / 逐网名净变化) ⇒ 不抄 agent 报告、不抄播报 ★
> ★**纪律**: ★**零写板** (板三证前后双读) · ★**零落表** · ★**零改生成器** (md5 前后对拍) · ★**零改闸判据方向** · ★**未替老板拍板** · ★**零外发** ★

---

## B1 · 结论摘要 (本轮 6 件实事)

| # | 件 | 实测结果 |
|---|---|---|
| ① | ★**原理图侧: 已定型, 且闸全绿** ★ | G1a 8/9 绿 (ERC=0 · 图脚数==表脚数 · KiCad 可打开可导出 · 网表尺子 · 脚表尺子 · 选型已落表 · 关机语义已决) ⇒ ★**只差 G1a-4** (4 条未落表: R3 `U_EN_SW` Value 还是脚级功能串 · R4 `D_ESD_USB_D` 仍 2 脚且 D− 裸奔 · R9 ESD 距 `J_USB_C` 47.99mm > 3.0mm) ★ ⇒ ★**原理图没在"画", 在"收最后 4 条落表"** ★ |
| ② | ★**PCB 侧: 图是画完了, 但板≠网表 ⇒ 不许投板** ★ | `check_pcb_nets` rc=1: **多余 2** (`C_VBUS_GND` pad1/pad2) · **同号异网 3** (`Q_PG` pad1↔pad3 极性对调 · `D_ESD_USB_D` pad1 应 `NET_USB_D_P_TYPEC` 实际 `USB_D_P_SRC`) · **158 个器件脚号还是占位(行序)不是规格针号** ⇒ ★**占位封装不整体换真实库封装 ⇒ 型号一定下来还得再改一次 ⇒ 板 md5 变第二次** (★`BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` §★同一句★) ★ |
| ③ | ★**G1 只差 1 项 = PCB 布线** ★ | 官方板三证 `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` ⇒ **34.87 天逐字节未动**; fresh DRC 实跑 **0 违规 / 45 unconnected** ⇒ ★**卡点是布线不是 DRC** ★ |
| ④ | ★**两处缺陷已定位并修掉 (本轮最有价值的产出)** ★ | ★**缺陷一 (L-112)**: 臂脚本归档的 `final_clrfix_*.kicad_pcb` 实为 **pre-clrfix 链板** (md5 与 `chain/final_chain` 逐字相同) ⇒ ★**闸读数与真终板脱节: 臂 z 报 DRC 15 真值 7 · 臂 aa 报 16 真值 9** ⇒ ★**修法已落臂 ab 脚本 (`cp /tmp/_clrfix_<TAG>_final.kicad_pcb`)** · ★**缺陷二 (L-113)**: 播报口径把「臂 aa 弄坏 4 个 + 修好 2 个」显示成"只差 2 个" ⇒ ★**逐网名净变化 = −2 ⇒ 臂 aa 判负 ⇒ 基线回臂 z** ★ |
| ⑤ | ★**hw-lead 取证交卷已独立复核通过** ★ | 交卷页 `HW/PCB/BOARD_ONEPASS_CONN_CAM_ESCAPE_PROBE.md` (54 行 · B1~B6 六块齐) · 闸 `HW/check_conn_cam_escape.py` **selftest 8/8 `ALL TESTS PASS` rc=0** · 对**臂 r** 真终板实跑 **rc=1 RED** (出脚区压脚 3 处 ⇒ **非恒绿**) · 对**臂 z** 真终板实跑 rc=1: 孔数 3 / 违反 |Δy|>=4.0 **0** / 走廊带 0 / 物理带 0 / Δy 全 5.2 / **压脚 9 处** ⇒ ★**结论: 孔清了铜没清 ⇒ 单旋钮已到天花板, 真坎是 GND 缝合链 y=52.150 横走出脚区** ★ |
| ⑥ | ★**臂 ab 已起跑 (唯一变量 = `PCB_RIPUP_ESC=1`, 基线 = 臂 z)** ★ | 起跑 19:46:19 · PID 12007 (setsid 脱离进程组) · 墙钟上限 8h→**12h** (★臂 t 死于 rc=124 墙钟不足·非机制无效★) · nohup 头 10 行**逐字含** `★trip020ab 唯一变量: PCB_RIPUP_ESC=1` ⇒ ★**变量真生效 (L-108 判据)** ★ · env 快照**补记了本臂实际值** ⇒ ★**起臂 1 分钟内自检过 (★L-108/L-98 判据★)** ★ |

---

## B2 · 验收标准自评 (逐条 通过 | 不通过 | 未验)

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 板三证全程未动 | ✅通过 | `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` 前后各读一次 (04:3x 与 20:0x) 逐字节相同 |
| 2 | 生成器/路由器源码一字未动 | ✅通过 | `state/gen_pcb_routing.py` md5 `cc758508…` · `state/.router_src_v50.py` md5 `0b5ad0e1…` (git 仅 untracked·无 diff) |
| 3 | hw-lead 交卷页 B1~B6 齐全 | ✅通过 | 6 个标题逐个 grep 到 |
| 4 | hw-lead 闸脚本 selftest 真过 | ✅通过 | 本机实跑 → `8/8 通过` + 末行 `ALL TESTS PASS` rc=0 |
| 5 | hw-lead 闸对臂 r 板能报红 (非恒绿) | ✅通过 | 本机实跑 rc=**1** · `=== RED (有红) ===` · 压脚 3 处 |
| 6 | 臂 z/aa 读数来自真终板 | ✅通过 | 两个真终板从 `/tmp` 抢救进 `tmp/iss449/<臂>/clrfix_final/` · 闸读数落 `state/.verify/20261211_0430_main/gate_clrfix_<臂>.txt` |
| 7 | 臂 aa 判负用逐网名净变化 | ✅通过 | 修好 2 (`BAT_CELL_P` `UART_RX`) · 弄坏 4 (`CSI_D0_D2_P` `I2C_B_SDA` `LED_R_D` `UART_TX`) ⇒ **净 −2** |
| 8 | 臂 ab A/B 干净 (只差一个旋钮) | ✅通过 | 与臂 z 脚本 diff (剔注释) 只有 4 处: tag 名 / `PCB_RIPUP_ESC=1` 块 / 墙钟 28800→43200 / 留证板拷贝路径 |
| 9 | 臂 ab 变量真生效 | ✅通过 | nohup 头 10 行逐字含 `★trip020ab 唯一变量: PCB_RIPUP_ESC=1` |
| 10 | 臂 ab 已出板 | ❌未验 | ★**在跑 (起跑 19:46, 典型 2~3h)** ★ ⇒ ★**收工后必须实跑闸 + 逐网名净变化 vs 臂 z, 才准下判词** ★ |
| 11 | hw-lead 交卷已签收 (ISS-449 台账) | ❌未验 | ★**本轮只独立复核了交付物真伪, 未落签收** ⇒ ★**签收要等它自己分片/会话文件也静默 ≥3 分钟 (L-1 判据)** ★ |

---

## B3 · 证据分级

- ★**[实测]** ★板三证 (4 次双读) · fresh DRC (官方板 0 违规 / 45 unc) · `check_pcb_nets` 逐条 (多余 2 / 同号异网 3 / 占位脚号 158) · G1a 8/9 逐条 · `check_netlist_selfconsistency --expect-resolved` 4 条未落表逐字 · hw-lead 闸 selftest + 两块板实跑 · 臂 z/aa 逐网名净变化 (26 vs 24 网名) · 三臂真终板 md5 与 DRC 逐条 · 臂 ab 起跑读数 (nohup + PID + 进程树) ★
- ★**[实测·源码逐字]** ★`gen_pcb_routing.py:489` `PCB_RIPUP_ESC` 门控 · `:3458` `_escape_blockers` 定义 (★旧 rip-up 只查起步格附近·看不到出脚走廊封堵★) · `:3626` 调用点 · **全文件无任何 `PCB_*TIME*/DEADLINE` 旋钮 ⇒ 臂 t 死于 rc=124 是结构性的 (墙钟) 而非机制无效** · `:2199` `anchor = self.escape_stub(net, pad)` (★GND 孔落 escape_stub 末端 ⇒ 规则只在环格路径生效·这就是 8 孔 Δy=+0.900 的根因★) ★
- ★**[推算·已标注未验]** ★臂 ab 能回收臂 z 的 5 个硬清单不通网中的几个 ⇒ ★**依据是臂 t 同机制实测回收过 4 个 (含 `CARRIER_BOARD_EN`/`CSI_D0_CK_P`/`CSI_D0_D0_P_SRC`/`CSI_D0_D1_P_SRC`·日志逐字★), 但臂 t 死时未出板 ⇒ 臂 ab 在臂 z 配方上的净收益【未验】** ★ ★

---

## B4 · 接口取值声明

★**本轮零接口变更** ⇒ 板侧 / 网表 / 脚表 / BOM / 真生成器 / 路由器源码 **全部零改动** ★
- 新增板侧沙盒件 (★非真源★): `tmp/iss449/run_arm_trip020ab.sh` (臂脚本副本) + `tmp/iss449/iss449f1g_trip020ab/` (产物目录) + `tmp/iss449/<臂>/clrfix_final/` (三个真终板抢救件)
- 新增判读件 (★只读产物★): `state/.verify/20261211_0430_main/` (官方板 DRC json + 三臂闸读数 + hw-lead 闸两板读数)
- 新增文档: `state/ROUND_LOG_main_2026-12-11_2000_arm_ab_launched_and_two_defects_fixed.md` · `state/LESSONS.md` L-112 / L-113

---

## B5 · 未决项与卡点

1. ★**板面真卡点 (投板阻塞)**: 官方板 45 个未连网 + 板≠网表 (2 多余 / 3 同号异网) + **158 个占位脚号** ⇒ ★**这一趟必须把占位封装整体换真实库封装, 否则型号一定下来板 md5 变第二次** ★
2. ★**臂 ab 未收工** ⇒ 收工后要实跑闸 + 逐网名净变化 vs 臂 z (★基线 = 臂 z·不是臂 aa★) 才准下判词
3. ★**hw-lead 交卷未签收** ⇒ 等它自己分片/会话文件静默 ≥3 分钟 (L-1) 后再落 ISS-449 签收
4. ★**G1a-4 的 4 条未落表** ⇒ `D_ESD_USB_D` 改 3 脚双通道 + 型号 `TPD2EUSB30DRTR` + `U_EN_SW` Value + ESD 距 `J_USB_C` ≤3.0mm ⇒ ★**仍不许单独先落 (随板那一趟同批)** ★
5. ★**CONN_CAM 缝合链 (孔清了铜没清)** ⇒ hw-lead 实测: 臂 z 压脚 9 处 · 缝合链 y=52.150 横走出脚区 ⇒ ★**可能要动源码 (★缝合链避开出脚区 / 窄焊盘长轴引出★) ⇒ ★要不要改由 main 拍·且改源码要 diff + 别人验** ★

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 板三证 (四次双读都该是这三个数)
md5sum HW/PCB/demo_mainboard.kicad_pcb; stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb

# ② 官方板 fresh DRC (只读·落项目盘)
bash state/kicad.sh pcb drc --output state/.verify/20261211_0430_main/official.drc.json \
  --severity-error --severity-warning --format json HW/PCB/demo_mainboard.kicad_pcb

# ③ 三臂真终板 (从 /tmp 抢救来的) 各自实跑闸
for a in trip020r trip020z trip020aa; do
  B=tmp/iss449/iss449f1g_$a/clrfix_final/final_clrfix_iss449f1g_$a.kicad_pcb
  python3 HW/check_sandbox_preflight_route_feasibility.py --board "$B" --drc "$B.drc.json" \
    --route-log logs/iss449/iss449f1g_$a/01_arm_route.log | grep -E "^  T(1|3|4|5|6|10|11) ·"
done

# ④ 臂 z vs 臂 aa 逐网名净变化 (L-113)
python3 - <<'PY'
import json,re
def unc(p):
    d=json.load(open(p,encoding='utf-8')); s=set()
    for it in (d.get('unconnected_items') or []):
        for i in it.get('items') or []):
            m=re.search(r'\[([^\]]+)\]', i.get('description') or '')
            if m: s.add(m.group(1))
    return s
z=unc('tmp/iss449/iss449f1g_trip020z/clrfix_final/final_clrfix_iss449f1g_trip020z.kicad_pcb.drc.json')
a=unc('tmp/iss449/iss449f1g_trip020aa/clrfix_final/final_clrfix_iss449f1g_trip020aa.kicad_pcb.drc.json')
print('修好',sorted(z-a)); print('弄坏',sorted(a-z)); print('净',len(z-a)-len(a-z))
PY

# ⑤ hw-lead 闸: selftest + 对臂 r 板必须 RED (非恒绿)
python3 HW/check_conn_cam_escape.py --selftest | tail -3
python3 HW/check_conn_cam_escape.py --board tmp/iss449/iss449f1g_trip020r/clrfix_final/final_clrfix_iss449f1g_trip020r.kicad_pcb | tail -5

# ⑥ 臂 ab: 起跑变量真生效 (L-108 判据) + 在跑
head -10 logs/iss449/iss449f1g_trip020ab/00_nohup.out | grep "唯一变量"
grep "本臂唯一变量实际值" logs/iss449/iss449f1g_trip020ab/03_arm_env_snapshot.txt
ps -ef | grep trip020ab | grep -v grep

# ⑦ 板↔网表差异 (板≠网表 ⇒ 不许投板)
bash state/pcbnew_py.sh state/check_pcb_nets.py 2>&1 | grep -E "多:|错:|C1 焊盘级等价"

# ⑧ G1a-4 翻面口径 (4 条未落表)
python3 HW/check_netlist_selfconsistency.py --expect-resolved 2>&1 | head -6
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `state/LESSONS.md` | ★**追加 L-112 (留证板错位 ⇒ 闸读数与终板脱节) + L-113 (臂胜负必须逐网名净变化·同板同口径)** ★ |
| `state/ROUND_LOG_main_2026-12-11_2000_arm_ab_launched_and_two_defects_fixed.md` | ★**本文件 (新)** ★ |
| `tmp/iss449/run_arm_trip020ab.sh` | ★**新臂脚本 (臂 z 副本 + `PCB_RIPUP_ESC=1` + 墙钟 12h + 留证板修法 + 快照补记实际值)** ★ |
| `tmp/iss449/iss449f1g_trip020ab/` | ★**臂 ab 产物目录 (在跑)** ★ |
| `tmp/iss449/<r\|z\|aa>/clrfix_final/` | ★**三个真终板从 /tmp 抢救进项目盘 (★tmpfs 一清就没★)** ★ |
| `state/.verify/20261211_0430_main/` | ★**官方板 DRC json + 三臂闸读数 + hw-lead 闸两板读数 (只读产物)** ★ |

---

## ★追加 (20:2x~20:5x · 第二个投板卡点 DNP 装配隔离 · 已独立复核)

### B1-补 · 新增卡点 (★独立于布线★)

★**投板现在有两个独立卡点** (★之前只有一个 = 布线 unc 45→0★):

| # | 卡点 | 实测 | 谁判的 |
|---|---|---|---|
| ① | ★**布线未归零** ★ | 官方板 unc 45 · DRC 0 · 板三证 35.55 天未动 | `stage_gate.py` G1 |
| ② | ★**DNP 装配隔离双通道旁路** ★ | ★**闸 rc=1 · 1/6 通过 · 5 条违规**★ | `HW/check_dnp_isolation_bypass.py` (hw-lead 12-11 20:18 · ISS-451) |

★**卡点② 的 5 条违规 (main 逐条复现·板三证跑前跑后未动)**:
- ★**T1 板面 DNP 标记 0 个** (★186 封装 grep DNP attr = 0 ⇒ **通道① 工具层完全失效**★)
- ★**T2 CPL 里 38 颗 BOM 判 DNP 的件** (★现役 `production/pos/demo_mainboard-pos.csv` 186 行全带坐标 ⇒ **贴片厂会照坐标贴上「不装」件**★)
- ★**T3 IPC-2581 里 38 颗标 `populate="true"`** (★装配端会照「装上」执行★)
- ★**T4 同一包两份产物对同一批位号 DNP 判定互相矛盾** (★kicad-bom ∩CPL = 12 vs BOM_v1 ∩CPL = 38★)
- ★**T6 生成器语义(逐行 ANY) vs gen_bom 语义(逐器件 ALL) 差 3 个在板位号** (`Q_ENVC` `U_DCDC_VIO`… 实测 `Q_ENVC`/`U_DCDC_VCORE`/`U_DCDC_VIO`) ⇒ ★**生成器会把 BOM 说「必装」的件标成 DNP ⇒ 装配端【少贴必装件】·比多贴不装件更难发现**★ ⇒ ★**这条是 5 条里最危险的**★

★**有解 (实测)**: `--exclude-dnp` 能把 CPL 收到 **183 行** (★但它只认板面 DNP 标记 ⇒ 必须先补通道①★) ⇒ **随「板那一趟」同批修** (改生成器 + 重出三件套 + 重跑闸) ⇒ ★**不许单独改投产包**★

### B2-补 · 复核时我自己错了一处 (L-115)

- ★**我第一遍复算 T6 得 4 个分歧位号 (多 `J_CHG`) ⇒ 第一反应是「闸漏了」** ★
- ★**复查**: 闸的 `main_pcb_rows()` = 逐字复刻生成器 `load_rows()` 的 `board == "MAIN_PCB"` 过滤; 而 `J_CHG` 的 11 行网表**全部 `board=HINGE`** (★board 列分布 = MAIN_PCB 404 / CHG_BOARD 94 / HINGE 15★) ⇒ ★**它不在 MAIN_PCB ⇒ 生成器不会给它打 DNP ⇒ 与 BOM(必装)一致 ⇒ 不是分歧** ★ ⇒ ★**闸对, 我错** ★
- ⇒ **LESSONS L-115**: 复核别人的闸 ⇒ **先读它逐字复刻了谁**, 再用同一口径复算; **自己的数比闸多时, 那个多出来的最可能是自己漏了过滤**。

### B3-补 · 臂 ab 的 A/B 干净性已实测

- ★**臂 ab 与臂 z 的 [PRIO] 段逐字一致** (★全量 diff = 0 行差异★) ⇒ ★**变量确实只在 rip-up 段起作用** (★`PCB_RIPUP_ESC` 的调用点就在 ripup_and_reroute 里★) ⇒ ★**A/B 干净 + 机制归因明确** ★
- 20:40 实况: 已布 60 网 / ok=False 12 · **已过 PRIO 段** (58 个优先网已布) ⇒ **正进入 rip-up 段 (变量生效段)** · 内存 available 11.2GB (★按 L-111 只跑文本/轻闸★) · 板三证未动。
