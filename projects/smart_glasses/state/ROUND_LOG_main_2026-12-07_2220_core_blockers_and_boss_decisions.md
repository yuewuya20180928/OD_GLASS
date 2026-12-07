# ROUND_LOG · main · 2026-12-07 22:20 · ISS-449 核心卡点 + 老板待拍板面

> ★**触发**: ★**老板直接问「现在的核心卡点是什么? 哪些问题是需要我拍板的」** ★
> ★**方法**: ★**双源实读 (★`needs_from` + `issue_log`·★两边都按 `decision` 过滤★)+ 闸读数逐条实算** ★
> ★**板只改一次纪律**: ★**零写板 · 零落真源表 · 零改真生成器 · 零外发 · 未替老板拍板** ★

---

## B1 · 结论摘要

### ★★① G1 核心卡点 = 布线侧 3 项 + 留证 1 项 + 板侧 1 项 ★★

★**基线 = 臂 r** (★当前最好: DRC 13 · unc 29 · T1 15/21 · 死腿 6★)

| # | 卡点 | 实测读数 | 性质 |
|---|---|---|---|
| ① | ★**T1 必须布通 21 条里不通 10 行** ★ | `ID_DETECT_1` / `I2C_B_SCL` ×2 / `KEY_CAM` / `UART_RX` / `DSI_D0_D3_N_SRC` / `CSI_D0_D3_N` / `DSI_D0_D1_P` / `DSI_D0_D0_P` / `DSI_D0_D2_N_SRC` | ★**布线** ★ |
| ② | ★**T6 未连网里清单外还有 21 个网名** ★ | `CARRIER_BOARD_EN` / `CSI_D0_CK_P` / `CSI_D0_D0_P_SRC` / `CSI_D0_D1_P_SRC` / `CSI_D0_D3_P` / `CSI_MCLK` / `DSI_D0_D2_P_SRC` / `DSI_D0_D3_N_SRC` / `DSI_D0_D3_P` / `I2C_B_SCL` / `ID_DETECT_1` / `KEY_CAM` / `LED_B` / `LED_B_D` / `RAIL_BOARD_5V` / `RESET_N_SOC` / `SENSOR_CORE` / `SPI_CSn_BOOT` / `UART_RX` / `UART_TX` / `VDD_3V3_IO` | ★**布线** ★ |
| ③ | ★**DRC 13 条 clearance** ★ | 闸 T5 | ★**布线** ★ |
| ④ | ★**布线留证缺 `unconnected_nets`** ★ | G1 fail-closed ⇒ 直接判红 | ★**随终板一起落·不额外要人** ★ |
| ⑤ | ★**G1a-4 = R4 未落表** ★ | `D_ESD_USB_D` 仍只有 2 焊盘 | ★**板侧·随板那一趟的 V-2 落表一起** ★ |

★**⇒ ①③ 是同一个动作 (布线攻关)· ④⑤ 是"那一趟"同批落的产物 ⇒ ⇒ 真正需要老板动手的只有【D_LED_G 外露】一件** ★

### ★★② 老板待拍板面 = 只有 4 条 (双源实读) ★★

★**源① `state/fragments/pm.yaml` `needs_from`**: ★74 条 → `waiting_on=boss` **12 条** → ★按 `decision` 过滤 ⇒ **已拍 10 · 真未拍 2** ★
★**源② `state/issue_log.yaml` `owner=boss` 未闭环**: ★**2 条** ★

| # | 事项 | due | 卡什么 | 我的建议默认值 |
|---|---|---|---|---|
| ★**①** ★ | ★**`D_LED_G` 外露不外露** ★ | 11-18 | ★**位置改不改 = 板 md5 变不变 ⇒ 必须排在「板只改一次」之前拍·否则板要改第二次·Gerber/投产包/留证链全部作废重做** ★ | ★**假设 B(无光孔·位置不动)** ★ |
| ② | SoM 载板形态 A=直接焊 76mm / B=载板 69mm | 11-18 | ★整机结构方案冻结 (★demo 板不受影响·走 BTB 座·**不卡 G1**★) | — |
| ③ | ISS-041 demo 板测试条件缺失 | 12-11 | G3 (★**不卡 G1**★) | — |
| ④ | ISS-116 工作方式改造 | 11-18 | 只差老板验签 (★**不卡 G1**★) | — |

### ★★③ 三条播报过期项 (已实读订正) ★★

| 播报说 | 实读结论 |
|---|---|
| "第一问仍是画甲台架板还是乙产品内板" | ★**已拍**: 老板 12-02 09:47「A组1按甲方案走」 (`boss_u1_upper_axis_board_trip_physical_product`.decided_at = 2026-12-02T09:47+08:00) ⇒ ★**上位轴 = 甲 = B160×100 / 8 层 / 板厚 1.60 · 改现役板一次 · 乙档整档作废** ⇒ ★**不用再拍** ★ |
| "C4 那 45 行 `c4_disposition` 机械落表" | ★**早已落完** (12-03 20:39) ⇒ ★45 行 `c4_disposition` 全部有值 = **21 必须布通 + 24 进遗留清单**; `legacy=True` 正好 24 行, 与 `c4_legacy_list_45.json` 的 24 行/23 网名对齐 ⇒ ★**这条待办不存在** ★ |
| "布线 unc 45→0" | ★**旧口径** (12-03 21:4x 已按老板 12-01「A组3=C4」改写) ⇒ ★真判据 = **① DRC=0 ② 留证逐条给 `unconnected_nets` ③ 未连网 ⊆ 遗留清单 (23 网名) ④ 必须布通 21 条全通** ★ |

### ★★④ 臂 u 终值 = 排序刀【完整终值也确认负收益】★★

| 臂 | T1 | DRC | 未连网 | 死腿 | 单边零铜 | 硬清单不通 |
|---|---|---|---|---|---|---|
| p | 13/21 | **10** | 31 | 8 | 8 对 | 8 |
| q | 15/21 | 22 | 26 | **6** | 6 对 | 6 |
| ★**r** ★ | 15/21 | 13 | 28 | **6** | 6 对 | **6** |
| ★**u** (排序刀) ★ | 15/21 | **19** | 29 | **9** | 9 对 | **7** |

★**⇒ 排序刀: DRC +6 · 死腿 +3 · 单边零铜 +3 对 · 硬清单不通 +1 ⇒ 全面变差 ⇒ 彻底判死** ★

---

## B2 · 验收标准自评

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 卡点逐条实算 | ✅**通过** | 臂 r 闸文件 `gate_iss449f1g_trip020r.txt` 逐条: T1 FAIL 通 15/21 · T5 FAIL 违规 13 条 · T6 FAIL 未连网 28 网名/清单外 21 个 |
| 2 | 老板待拍板面双源扫描 | ✅**通过** | `pm.yaml` 74 条 needs_from → waiting_on=boss 12 条 → 按 `decision` 过滤已拍 10/未拍 2; `issue_log` owner=boss 未闭环 2 条 ⇒ 合计 4 条 |
| 3 | 板框甲/乙已拍 | ✅**通过** | `boss_u1_upper_axis_board_trip_physical_product` decided_at = 2026-12-02T09:47+08:00 (12-02「A组1按甲方案走」) |
| 4 | C4 45 行已落完 | ✅**通过** | `c4_disposition_landing_45.json` 的 `c4_disposition` 分布 = {必须布通: 21, 接受不布通·进遗留清单: 24}; `legacy=True` 24 行 |
| 5 | G1 判据口径 | ✅**通过** | `state/stage_gate.py` L265-305 逐行读; 当前 G1 缺口实读 = 「布线留证缺 `unconnected_nets`」 |
| 6 | 臂 u 终值 | ✅**通过** | 21:47:02 收工 (`00_nohup.out` 「全流程结束」); 闸 T1 15/21 · T5 违规 19 · T6 未连网 29 · T11 死腿 9 · C4 分桶硬清单不通 7 个 |
| 7 | 板面零变化 | ✅**通过** | md5 `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · `2026-11-06 07:07:17` ⇒ **31 天逐字节未动** |

---

## B3 · 证据分级

- ★**[实测]** ★全部闸读数 (臂 p/q/r/u 四臂对照 + G1 逐条缺口) ★
- ★**[实测]** ★老板待拍板面 4 条 (双源 + `decision` 过滤) ★
- ★**[实测]** ★三条播报过期项 (12-02 拍板记录 / 12-03 落表文件 / 12-03 判据改写) ★
- ★**[推算]** ★**"排序刀全面变差 ⇒ 彻底判死" ⇒ ★【已验】(★完整终值四轴对照★)★** ★
- ★**[推算]** ★**"④⑤ 不额外要人" ⇒ ★【已验】(★两者都随「板那一趟」同批落·★机制确定★)★** ★

---

## B4 · 接口取值声明

★**本轮零接口变更** ⇒ ★**板侧 / 网表 / 脚表 / BOM / 真生成器 全部零改动** ★

---

## B5 · 未决项与卡点

★**见 B1 ①②③④** ★

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ★① G1 逐条缺口 ★
python3 state/stage_gate.py 2>&1 | grep -A6 "【G1】"

# ★② 臂 r 四轴 (基线) ★
grep -E "T1 ·|T5 ·|T6 ·|⇒ 死腿|单边零铜" tmp/iss449/iss449f1g_trip020r/gate_iss449f1g_trip020r.txt

# ★③ 臂 u 终值 (排序刀) ★
grep -E "T1 ·|T5 ·|T6 ·|⇒ 死腿|单边零铜" tmp/iss449/iss449f1g_trip020u/gate_iss449f1g_trip020u.txt
tail -3 logs/iss449/iss449f1g_trip020u/00_nohup.out

# ★④ 老板待拍板面 (双源 + decision 过滤) ★
python3 - <<'PY'
import yaml
d=yaml.safe_load(open("state/fragments/pm.yaml",encoding="utf-8"))
nf=[n for n in d.get("needs_from") or [] if isinstance(n,dict)]
b=[n for n in nf if str(n.get("waiting_on","")).lower()=="boss"]
print(f"waiting_on=boss {len(b)} 条 ⇒ 已拍 {len([n for n in b if n.get('decision')])} · 未拍 {len([n for n in b if not n.get('decision')])}")
for n in b:
    if not n.get("decision"): print("  未拍:", n.get("key"), "| due:", n.get("due"))
PY
python3 -c "
import yaml
d=yaml.safe_load(open('state/issue_log.yaml',encoding='utf-8'))
i=d['issues']; i={x.get('id'):x for x in i} if isinstance(i,list) else i
print('owner=boss 未闭环:', [k for k,v in i.items() if v.get('owner')=='boss' and v.get('status') not in ('closed','verified','deferred','wontfix')])"

# ★⑤ 三条过期项复核 ★
python3 -c "
import yaml,json
d=yaml.safe_load(open('state/fragments/pm.yaml',encoding='utf-8'))
for n in d['needs_from']:
    if n.get('key')=='boss_u1_upper_axis_board_trip_physical_product': print('板框 decided_at:', n.get('decided_at'))
c=json.load(open('logs/iss428/c4_disposition_landing_45.json'))
import collections; print('C4 45 行:', dict(collections.Counter(r['c4_disposition'] for r in c['rows'])))"
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `state/LESSONS.md` | ★**追加 L-101** (★双源扫待拍板面 + 按 decision 过滤 + 清单会过期要实读 + 回答卡点要给闸的逐条距离★) ★ |
| `state/.bak_LESSONS_20261207_2220_pre_l101.md` | ★备份 ★ |
| `state/ROUND_LOG_main_2026-12-07_2220_core_blockers_and_boss_decisions.md` | ★本文件 ★ |
| `state/issue_log.yaml` | ★ISS-449 追加式注记 (★其余 442 条逐字未变★) ★ |

★**零写板 · 零落真源表 · 零改真生成器 · 零改闸 · 零外发 · 未替老板拍板** ★
