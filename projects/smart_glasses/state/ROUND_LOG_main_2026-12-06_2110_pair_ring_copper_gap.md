# ROUND LOG · main · 2026-12-06 21:1x · ISS-449 · ★★★差分对 DRC 的根因: 「格距 ≠ 铜净距」★★★

> ★**一句话**: ★**官方板所有差分对的铜-铜净距 = 0.2500mm (精确), 臂 = 0.1140mm ⇒ 差分对走廊用【格数】判合法 (ring 2 = 格距 0.25mm), 但 DRC 判的是【铜净距】(0.25 − 0.125 − 0.125 = 0.0) ⇒ ⇒ 布线期就放行了 DRC 会红的几何 ⇒ 臂 m 那 18 条 DRC 里的 8 条 USB 差分对自撞就是这么来的** ⇒ ⇒ ★**修法: 新增 env 门控 `PCB_PAIR_RING_MIN` (默认 2 = 逐位不变) ⇒ 臂 `trip020p` 设 4 ⇒ 铜净距 0.25mm = 与官方板逐位一致** ★

## B1 · 结论摘要（带数字）

### ① ★逐段量几何（官方板 vs 臂，五个阶段全量）★

| 对象 | 官方板 `demo_mainboard` | 臂 trip020m（raw 路由输出） |
|---|---|---|
| `NET_USB_D_P_TYPEC` ↔ `NET_USB_D_N_TYPEC` 铜-铜净距 | ★**0.2500mm** ✔ | ★**0.1140mm** ✘ |
| `CSI_D0_CK_P` ↔ `CSI_D0_CK_N` | 0.2500mm ✔ | 0.8107mm ✔ |
| `DSI_D0_CK_P` ↔ `DSI_D0_CK_N` | 1.5178mm | 2.1544mm |
| `CSI_D0_D0_P` ↔ `_N` | 缺铜 | 0.2654mm ✔ |

★**链与 clrfix 都不是元凶**：`raw` / `chain s1_straight` / `s2_combo` / `final_chain` / `clrfix 终板` ⇒ **五个阶段的 USB 净距全是 0.1140mm** ⇒ 问题在路由期就在。

### ② ★臂 m 的 18 条 DRC 违规分类（★全 `clearance`）★

| 组 | 条数 | 实际净距 | 涉及 |
|---|---|---|---|
| ★**USB 差分对自撞** ★ | **8** | ★**0.1000 / 0.1140 / 0.1250 / 0.1500 / 0.1500 / 0.1500 / 0.1755 / 0.1760** ★ | `NET_USB_D_P_TYPEC` ↔ `NET_USB_D_N_TYPEC` + `D_ESD_USB_D.pad2` |
| 差分对过孔↔走线「边际」 | 7 | 0.1937 | `CSI_D0_D1_P`↔`CSI_D0_D1_N` · `DSI_D0_CK_P_SRC`↔`DSI_D0_CK_N_SRC` · `DSI_D0_D2_P`↔`DSI_D0_D2_N` 等 |
| clrfix 轮换出来的「边际」 | 3 | 0.1937 | `LED_R_D` ↔ via `SYS`（★clrfix 收窄一条 ⇒ 暴露下一条 ⇒ 脚本自己的注释写明这个机制★） |

⇒ ★**8 条 USB + 7 条差分对边际 = 15 条都指向同一件事: 差分对的「并排几何」没被真正约束住** ★

### ③ ★根因（代码级 · `state/gen_pcb_routing.py`）★

```
PAIR_RING = 2                      ← 代码注释写「2 格 = 0.50mm」
栅格 g = 0.125mm
profiles = [ring 2, 4, 6, 8]       ← 差分对走廊的引导图圈数
```

- ★**`ring 2` 的真实含义 = 格距 2×0.125 = 0.25mm 中心距**（★不是注释说的 0.50mm★）
- ★**铜-铜净距 = 0.25 − 0.125(半宽) − 0.125(半宽) = 0.0mm** ★
- ★**而 A* 的合法性判据比的是【格距】**（0.25 ≥ `CLEAR` 0.2 ✔）⇒ **比 DRC 判的铜净距松了整整一格** ⇒ ⇒ **布线期就放行了 DRC 会红的几何** ★
- ★**臂日志自己打出来就是 `[PAIR] NET_USB_D_P_TYPEC / NET_USB_D_N_TYPEC ok=True/True … 间距=0.125`** ⇒ ★**路由器「知道」自己只留了 0.125 还是照布了** ⇒ ⇒ **没有任何一道闸拦它** ★

### ④ ★修法（已落地 · env 门控 · 默认逐位不变）★
- `state/gen_pcb_routing.py` 新增 `PCB_PAIR_RING_MIN`（★默认 2 ⇒ `profiles` 仍是 (2,4,6,8) ⇒ **既有臂逐位可复现**★）
- ★**臂 `trip020p`** = 臂 m 配方 + `PCB_PAIR_RING_MIN=4` ⇒ 格距 0.5mm ⇒ 铜净距 0.25mm ⇒ **与官方板逐位一致** ⇒ ★**那 8 条 USB DRC 违规应当消失** ★（PID 566527）
- ★**另两臂在飞**: `trip020n`（优先名单再改序 · PID 563649）· `trip020o`（`PCB_BUDGET_ESCALATE=1` · PID 563782）⇒ ★**三臂各用自己的独立脚本副本（L-93 新规矩）** ★

## B2 · 验收标准自评
| # | 验收线 | 判定 | 证据 |
|---|---|---|---|
| 1 | 官方板 vs 臂的差分对净距实测 | **通过** | 逐 segment 块解析 + 铜-铜净距算式（宽/中心距） |
| 2 | 链/clrfix 是否元凶 | **通过** | 五阶段净距全 = 0.1140 ⇒ 排除 |
| 3 | 18 条 DRC 违规分类 | **通过** | DRC json 的 `actual x.xxx mm` + items 逐条读 |
| 4 | 根因定位到代码 | **通过** | `gen_pcb_routing.py` 的 `PAIR_RING=2` / `profiles` / 栅格 0.125 三处实读 |
| 5 | 修法默认不改变既有行为 | **通过** | `PCB_PAIR_RING_MIN` 默认 2 ⇒ profiles 序列逐位相同 |
| 6 | 代码语法 + 臂 p 在飞 | **通过** | `ast.parse` 通过 · PID 566527 |
| 7 | 臂 p 终值（USB 净距 + DRC 条数） | **未验** | ★臂在跑 ⇒ 终值待出★ |
| 8 | 板三证未动 | **通过** | `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` |

## B3 · 证据分级
- **[实测]** 两板逐段净距 · 五阶段净距 · 18 条违规的 `actual` 值与 items · 臂日志的 `间距=0.125` · 代码三处实读 · 臂 p 的 env 与进程
- **[推算]** 「ring 4 ⇒ 铜净距 0.25 ⇒ USB 那 8 条消失」⇒ 几何推算（★待臂 p 终值验证★）
- **[官网]** 无
- **[0数据]** 官方板这 18 条 DRC 为 0 时用的**布线器版本**（11-06 那版路由器已被后续改动覆盖 ⇒ ★已不可复现★）

## B4 · 接口取值声明
- `PCB_PAIR_RING_MIN` = **2**（默认 · 逐位不变）· 臂 p 用 **4**
- 臂 p 其它配方 = 臂 m 逐位相同（顺序刀 + 几何刀 + 29 网名前置 + `PCB_W_MIN=0.20` + 同一 RESERVE 串 md5 `1950683f…`）

## B5 · 未决项与卡点
1. ★**臂 n/o/p 终值待出**（≈2~3h 机时 + 链 20min）⇒ 下一轮收
2. ★**官方板 11-06 那版路由器已被覆盖 ⇒ 「官方工艺」不可完整复现** ⇒ ★只能逐条比【规范量】(差分对净距 0.25 / 铜宽 0.25 / 层分配) ★
3. ★**0.1937mm 那 7 条「边际」违规** = 刚好差 0.0063mm ⇒ 要么 ring 4 顺带拉开，要么单独处理
4. ★**离「unc 0」仍差 36 条** ⇒ G1 的「布线 45→0」= 超越官方板 9 条以上 ⇒ 最终要么继续逐簇攻，要么老板裁闸/裁甲口径（★main 不代拍★）

## B6 · 自证复现命令
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 官方板 USB 差分对净距 (逐段解析)
python3 - <<'PY'
import re,math,collections
def segs(p):
    t=open(p,encoding='utf-8',errors='replace').read(); out=collections.defaultdict(list)
    for m in re.finditer(r'\(segment\b',t):
        i,d,j=m.start(),0,m.start()
        while j<len(t):
            c=t[j]
            if c=='(':d+=1
            elif c==')':
                d-=1
                if d==0:break
            j+=1
        b=t[i:j+1]
        nt=re.search(r'\(net "([^"]*)"\)',b); ly=re.search(r'\(layer "([^"]*)"\)',b)
        s=re.search(r'\(start ([-\d.]+) ([-\d.]+)\)',b); e=re.search(r'\(end ([-\d.]+) ([-\d.]+)\)',b)
        w=re.search(r'\(width ([-\d.]+)\)',b)
        if nt and ly and s and e: out[nt.group(1)].append((ly.group(1),float(s.group(1)),float(s.group(2)),float(e.group(1)),float(e.group(2)),float(w.group(1)) if w else 0))
    return out
S=segs('HW/PCB/demo_mainboard.kicad_pcb')
A=S['NET_USB_D_P_TYPEC']; B=S['NET_USB_D_N_TYPEC']
best=min(math.dist((a[1],a[2]),(b[3],b[4]))-a[5]/2-b[5]/2 for a in A for b in B if a[0]==b[0])
print('官方板 USB 两腿最近铜净距 =',round(best,4),'mm')
PY
# ② 臂日志自曝的间距读数
grep -n "NET_USB_D_P_TYPEC" logs/iss449/iss449f1g_trip020m/01_arm_route.log | head -3
# ③ 代码门控
grep -n "PCB_PAIR_RING_MIN" state/gen_pcb_routing.py
# ④ 三臂在飞
ps -eo pid,etime,cmd | grep -E "f2run_trip020[nop]" | grep -v grep
```
★**零写官方板 · 零落真源表 · 零外发 · 未替老板拍板** ★


★★**【★追加式订正 · 2026-12-06 22:4x · main · ★把上一轮说过头的一句就地改掉·老字一字未删★】★★
★★**订正对象**: ★**「臂日志打的是 `间距=0.125` ⇒ ⇒ ★**路由器【知道】自己只留了 0.125 还是照布了, 没有一道闸拦它**」** ★★ ⇒ ★**这句是错的, 收回** ★
★★**为什么错 (★本机把 `_min_gap` 读穿了★)**: ★**`_min_gap()` 量的是【格心距】** (★它取两条网的 track 经过的格子集合, 找 8-邻域相邻的格子对, 距离 = 格距★) ⇒ ★**最小值 = 0.125×hypot(1,1) = 0.1768, 正交相邻 = 0.125** ⇒ ★**它不是铜-铜净距** ⇒ ★**铜宽 0.25mm 的线在 0.125 栅格上跨 2 格 ⇒ 中心距 0.364mm 的两条线其格子集合必然重叠/相邻 ⇒ ⇒ 「间距=0.125」只说明【两网用到了相邻格子】** ★ ★★ ⇒ ★**用同一口径量官方板: 也是 0.125** (★官方板真实铜净距 0.2500·臂 0.1140★) ⇒ ⇒ ★**⇒ 这个日志口径对「官方 0.25 / 臂 0.114」一视同仁 ⇒ ⇒ ⇒ ★★差分对间距至今【没有任何机器闸在管】★★** ★ ★★ ⇒ ★**所以真相是两条, 不能混成一条**: ★**(a) 臂的铜几何真的差了一倍 (0.1140 vs 0.2500, ★这是铜几何实测·成立★)** · ★**(b) 路由器日志里那个「间距=」测不出这件事 ⇒ ⇒ ⇒ 缺的正是【一道按铜几何判的闸】** ★ ★★ ⇒ ★**同口径的第二个订正**: ★**「臂 p 的日志间距没变 ⇒ ring 4 没生效」这个判读【不成立】** ⇒ ★**⇒ 臂 p 的判决必须看【终板铜净距】⇒ ⇒ 已建闸 `HW/check_diff_pair_copper_gap.py` 用它判** ★
★★**⇒ 已补建闸 (★main 2026-12-06 22:3x·★)★**: ★**`HW/check_diff_pair_copper_gap.py`** (★走 pcbnew API·★密集采样 0.02mm + 空间哈希 + **只比同层** ⇒ ★**真几何最小距离**★) ★★ **读数**: ★**官方板 0 红 (22 对·★它自己在 3 对 SRC 上恰好卡在 0.2000·判据带 1e-6 宽容·★) · 臂 trip020m 1 红 (`NET_USB_D_P_TYPEC|NET_USB_D_N_TYPEC` = 0.1000mm)** ★ ★★ **自测**: ★**rc=0 末行 `★ALL TESTS PASS` (★2 正向 + 2 反向 + 1 边界·★反向1: 判据抬到 0.30 ⇒ 官方板必须变红 (8 红)·反向2: 判据降到 0.10 ⇒ 臂 USB 对转绿·★证明闸不是恒绿也不是恒红★)** ★ ★★ **判决口径**: ★**臂 p 的验收线 = 「用本闸量臂 p 的终板 ⇒ USB 对铜净距 ≥ 0.20mm ⇒ 红项 = 0」** ★ ★★ ⇒ ★**⇒ 这道闸把「官方板是下限参照」变成了可执行的门** ★ ★
