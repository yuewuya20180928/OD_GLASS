# 「板那一趟」S1 改名漂移检测面收口 · 真相页

> ★**单号**: ISS-438 (★cont1 断点续做·★上一趟 11:30~13:36 的技术改动已在盘且是绿的·★本单只补交卷凭据★) · ★**owner**: sw-lead (软件总工) · ★**verify_by**: main (项目总工) · ★**job**: cron `fb67af40` (ARS45 队列自动派活) ★
> ★**性质**: ★**执行已签收的修复规格 (ISS-422 真相页 §4-3 三步走) + 让机器判红** ★ ⇒ ★**零写板 · 零落表 · 零挂链 · 零改既有闸判据方向 · 零外发 · 不代拍 · 不自签台账** ★
> ★**本单唯一改动的既有文件**: ★`SW/tools/check_sw_ref_reachability.py` (★main 本轮授权的例外范围·brief §3①★) ★ · ★**其余既有文件一个字节没动** ★ · ★**新闸 `SW/tools/check_sw_rename_detect_repair.py` 是 ISS-422 的已签收交付物·不在本单授权表内·本单一个字都没改它** ★
> ★**本机实跑**: `yuewuya-RedmiBook-14` · Linux 7.0.0-42-generic · Python 3 · Asia/Shanghai · 2026-11-30 11:3x~12:0x (★上一趟的技术改动★) + 2026-11-30 14:2x~14:3x (★本单 cont1 的现跑读数★) ★
> ★**证据分级**: ★`[实测]` = 本机实跑读数 · ★`[官方]` = 工具/规格自身声明的口径 (★源码实读★) · ★`[推算]` = 由实测读数算出来的 · ★`[0数据]` = 本单没有任何数据支撑 ★

---

## §0 · 题面基线 (★每条标明是哪台命令跑出来的★)

### §0-1 · 开工前 (★`tmp/iss438/before/` 逐份留证·★11:3x~11:4x 那一趟的 sweep★)

| # | 读数 | 来源命令 | 等级 |
|---|---|---|---|
| 1 | ★源闸裸跑 **rc=0** · 分布 `DESIGNATOR_OK 213 / DRIFT 0 / MISSING 3` (★判定行「✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内」★)★ | `python3 SW/tools/check_sw_ref_reachability.py --brief` (★留证 `tmp/iss438/before/ref_brief.txt`★) | ★[实测]★ |
| 2 | ★源闸 `--selftest` **rc=0** · **反向用例 7/7 通过** · 末行「✅ 反向用例全抓到 ⇒ 判据真在被读」★ | `python3 SW/tools/check_sw_ref_reachability.py --selftest` (★留证 `tmp/iss438/before/ref_selftest.txt`★) | ★[实测]★ |
| 3 | ★源闸 md5 = `1c4e74aafd772e84c7908f7e199d7208` · size 42845 B · mtime `2026-11-18 16:21:19` (★开工前副本 `tmp/iss438/source_gate_BEFORE.py` 逐字同 md5★)★ | `md5sum` + `stat` | ★[实测]★ |
| 4 | ★修复闸裸跑 **rc=1** · 红项 `T1 / T2 / T3 / T4 / T5` (★`T6` 绿★) | `python3 SW/tools/check_sw_rename_detect_repair.py` | ★[实测]★ |
| 5 | ★修复闸 `--selftest` **rc=0** (★末行 `ALL TESTS PASS`★) | `python3 SW/tools/check_sw_rename_detect_repair.py --selftest` | ★[实测]★ |
| 6 | ★覆盖闸裸跑 **rc=1** · 红项 `T1 / T2 / T3` | `python3 SW/tools/check_sw_rename_detect_coverage.py` | ★[实测]★ |
| 7 | ★`ref_v2` **rc=1** · `ref_v2_selftest` **rc=1** · `chain_coverage` **rc=1** · `gate_health` **rc=1** · `silent_skip` **rc=1** · `mustchange` **rc=1** · `sw09_dryrun` **rc=0** | 逐个跑 (★见 §5 前/后对照表★) | ★[实测]★ |
| 8 | ★板三证 md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17` · 三张真源表 md5 `6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8`★ | `md5sum` + `stat` | ★[实测]★ |

### §0-2 · 开工前最关键的一条 (★ISS-422 规格 §0-2 的读数·★本单逐条复现★)

★**改名漂移检测面已失守 139 条** ★ —— 源表 74 条 vs 现跑重建 213 条 ⇒ **缺 139 条**; ★**且那 5 个 token 在 P1 场景彻底落空** ★:

```
★场景 P1 落空清单: CHG_GND_STAR, J_DEBUG, L_CHG, R_SER_SPI_CSn, SW_KEY_CAM
★场景 P2 落空清单: CHG_GND_STAR, L_CHG, R_SER_SPI_CSn, SW_KEY_CAM
```

★来源命令 = `python3 SW/tools/check_sw_rename_detect_repair.py` (★`T1` 段 · 开工前读数·★见 `tmp/iss438/before/repair.txt`★) ★ · 等级 ★[实测]★

### §0-3 · 开工前的真源状态 (★为什么 T4 必红★)

| 项 | 读数 | 等级 |
|---|---|---|
| ★仓内受控真源 `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json`★ | ★**不存在** ⇒ `T4` fail-closed 判红 (★规格 §6-1 的设计意图★)★ | ★[实测]★ |
| ★真源格式 `sw-rename-truth-source/v1` · `rows` 218 条 · `rows_renamed` 186 条★ | ★**开工前无文件** ⇒ 上述数字是本单新建后的读数★ | ★[实测]★ |

### §0-4 · ★本单 cont1 的盘上现读 (★2026-11-30 14:2x~14:3x·★本机实跑·★rc 一律 `cmd > out 2>&1; echo $?` 捕获★)★

| # | 读数 | 来源命令 | 等级 |
|---|---|---|---|
| 1 | ★源闸 md5 = `8a49de6ad0ca81c6198b531705e73091` · size 50528 B · mtime `2026-11-30 13:17:37`★ | `md5sum` + `stat` | ★[实测]★ |
| 2 | ★源闸裸跑 **rc=0** · 分布 `DESIGNATOR_OK 213 / DRIFT 0 / MISSING 3` · 判定行「✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内」★ | `python3 SW/tools/check_sw_ref_reachability.py --brief` (★留证 `tmp/iss438/cont1_ref_brief.txt`★) | ★[实测]★ |
| 3 | ★源闸 `--selftest` **rc=0** · 末行逐字「**反向用例: 12/12 通过**」+「**✅ 反向用例全抓到 ⇒ 判据真在被读 (★不是把红灯调没 ★)**」★ | `python3 SW/tools/check_sw_ref_reachability.py --selftest` (★留证 `tmp/iss438/cont1_ref_selftest.txt`★) | ★[实测]★ |
| 4 | ★`--freeze-registry` **rc=0** · 解析条数 = **213** · stdout 自报条数 = **213** · 源文件块条数 = **213** · 集合相等 = **是 (★集合完全相等★)** · 缺 0 条 / 陈旧 0 条★ | `python3 SW/tools/check_sw_ref_reachability.py --freeze-registry` (★现跑·★条数不许写死·L-38★) | ★[实测]★ |
| 5 | ★修复闸裸跑 **rc=1** · 红项 = `T1` / `T6` (★`T2`/`T3`/`T4`/`T5` 全绿★) · 末行「[FAIL] T1: ★★收窄效应量 = 0 (★收窄前 vs 收窄后读数逐条相同★) ⇒ 收窄没起作用 ⇒ 判红」★ | `python3 SW/tools/check_sw_rename_detect_repair.py` (★留证 `tmp/iss438/cont1_repair.txt`★) | ★[实测]★ |
| 6 | ★修复闸 `--selftest` **rc=1** · 末行逐字「**反向用例: 3/7 通过**」+「**❌ 有用例没抓到 ⇒ 判据可能没被真读**」· ⇒ **3/7 通过** (★失败的 4 条 = `RT-a` / `RT-b` / `RT-e` / `RT-g`★)★ | `python3 SW/tools/check_sw_rename_detect_repair.py --selftest` (★留证 `tmp/iss438/cont1_repair_selftest.txt`★) | ★[实测]★ |
| 7 | ★板三证 md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17.362193413` · 三张真源表 md5 `6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8`★ | `md5sum` + `stat` | ★[实测]★ |
| 8 | ★零挂链: `grep -c check_sw_rename_detect_repair state/gate_check.py` = **0** · `grep -c check_sw_rename_detect_coverage state/gate_check.py` = **0**★ | `grep -c` | ★[实测]★ |

★**★上表第 4 条的机器输出全文 (★集合相等的校验输出·★这就是「冻结表已重建」这句话的凭据★)★**:

```
★ISS-438 cont1 · 冻结表集合相等校验 (★本机实跑·★脚本 `tmp/iss438/cont1_freeze_verify.py`★)
★命令: python3 SW/tools/check_sw_ref_reachability.py --freeze-registry
★rc = 0

★现跑重建条数 (★解析 stdout 的 DESIGNATOR_REGISTRY 块★) = 213 条
★现跑 stdout 自报条数 (★末行「★共 N 条★」★)              = 213
★源文件 DESIGNATOR_REGISTRY 块条数                        = 213 条
★解析条数 == 自报条数                                     = True

★集合相等校验: 源表集合 == 现跑重建集合 ⇒ True
★缺 (源表有·重建没有) = 0 条 · 陈旧 (重建有·源表没有) = 0 条

★开工前源表条数 (★tmp/iss438/source_gate_BEFORE.py★) = 74 条
★重建后新增条数 = 现跑 213 − 开工前 74 = 139 条
★差集清单留证 ⇒ logs/iss438/freeze_diff_139.txt

★源闸 md5 (交付后) = 8a49de6ad0ca81c6198b531705e73091
★源闸 md5 (开工前) = 1c4e74aafd772e84c7908f7e199d7208
```

---

## §1 · 那 5 个落空 token 的逐条处置 (★每条: 落进哪个分类 / 为什么落不进 `FAIL_CLASSES` / 我怎么让它落进去 / 反向用例★)

### §1-1 · 处置前 (★ISS-422 规格 §3 的表·★本单逐条复核★)

| ★旧名 (被改掉的那个名字)★ | ★开工前命中规则★ | ★开工前分类★ | ★为什么它落不进 `FAIL_CLASSES` (`DESIGNATOR_DRIFT` / `DESIGNATOR_MISSING`)★ |
|---|---|---|---|
| ★`CHG_GND_STAR`★ | ★C11★ | ★NET_NAME★ | ★信号命名空间 (`CHG_` ∈ SIGNAL_PREFIXES) ⇒ 它在【任何】口径下都被判成网名 ⇒ 永远进不了 FAIL_CLASSES★ |
| ★`J_DEBUG`★ | ★C3★ | ★NET_NAME★ | ★位号与网名同名 (`HW/netlist_v1.csv` 里它的 `net` 列就写着 `J_DEBUG`) ⇒ 网名口径先命中 ⇒ 永远进不了 FAIL_CLASSES★ |
| ★`L_CHG`★ | ★C10★ | ★DOC_INTERNAL★ | ★物理量命名空间 (`L_` ∈ PHYSICS_PREFIXES) ⇒ 它在【任何】口径下都被判成物理符号 ⇒ 永远进不了 FAIL_CLASSES★ |
| ★`R_SER_SPI_CSn`★ | ★C7★ | ★DOC_INTERNAL★ | ★后缀含小写字母 (`CSn` 的 `n`) ⇒ 它在【任何】口径下都被判成物理符号 ⇒ 永远进不了 FAIL_CLASSES★ |
| ★`SW_KEY_CAM`★ | ★C13★ | ★DOC_INTERNAL★ | ★软件侧命名空间 (`SW_` 前缀) ⇒ 它在【任何】口径下都被判成软件侧编号 ⇒ 永远进不了 FAIL_CLASSES★ |

### §1-2 · 处置后 (★本单交付★)

★**处置办法 = 走【路线 A】**: ★**不豁免、不加白名单、不改 `FAIL_CLASSES`、不改 `classify()` 的优先级顺序** ★ ⇒ ★**只做一件事: 把这 5 个名字【连同全部 186 个待改名旧名】一起收进【重建后的 213 条冻结表】** ★
★**为什么这样它们就落进 `FAIL_CLASSES` 了**: ★`classify()` 的命中顺序是 `C1 live → C2 冻结表 → C3 网名 → … → C13 软件侧 → C14 兜底`★ ⇒ ★**只要旧名在冻结表里, `C2` 就【先于】那些把它吞掉的规则命中 ⇒ 直接判成 `DESIGNATOR_DRIFT` (∈ `FAIL_CLASSES`) ⇒ 被抓** ★
★**处置后逐条读数** (★`python3 SW/tools/check_sw_rename_detect_repair.py` 实跑·`T2` 段★): ★**冻结表=current: P2 落空 0 条 · 冻结表=rebuilt: P2 落空 0 条** ★ ⇒ ★**186/186 全抓到 · 落空 0 条** ★ · 等级 ★[实测]★

| ★旧名★ | ★处置后命中规则★ | ★处置后分类★ | ★落在 `FAIL_CLASSES` 里吗★ | ★反向用例 (★源闸 `--selftest`·★证明改名后仍被抓·不是豁免★)★ |
|---|---|---|---|---|
| ★`CHG_GND_STAR`★ | ★**C2 (冻结表)**★ | ★**`DESIGNATOR_DRIFT`**★ | ★**是** (∈ `FAIL_CLASSES`)★ | ★`RC-8` ★★改名漂移:CHG_GND_STAR★★ |
| ★`J_DEBUG`★ | ★**C2 (冻结表)**★ | ★**`DESIGNATOR_DRIFT`**★ | ★**是** (∈ `FAIL_CLASSES`)★ | ★`RC-9` ★★改名漂移:J_DEBUG★★ |
| ★`L_CHG`★ | ★**C2 (冻结表)**★ | ★**`DESIGNATOR_DRIFT`**★ | ★**是** (∈ `FAIL_CLASSES`)★ | ★`RC-10` ★★改名漂移:L_CHG★★ |
| ★`R_SER_SPI_CSn`★ | ★**C2 (冻结表)**★ | ★**`DESIGNATOR_DRIFT`**★ | ★**是** (∈ `FAIL_CLASSES`)★ | ★`RC-11` ★★改名漂移:R_SER_SPI_CSn★★ |
| ★`SW_KEY_CAM`★ | ★**C2 (冻结表)**★ | ★**`DESIGNATOR_DRIFT`**★ | ★**是** (∈ `FAIL_CLASSES`)★ | ★`RC-12` ★★改名漂移:SW_KEY_CAM★★ |

★**反向用例怎么证的 (★不是靠嘴说★)**: ★本单在源闸 `--selftest` 里加了 **5 条反向用例** (`RC-8` ~ `RC-12`), 各自把一个旧名在沙盒里改名 (★板 + 三张网表 `ref` 列一起改 ⇒ 旧名从 live 里消失★) ⇒ ★闸必须判红【且必须点名 `改名漂移:<旧名>`】★ ⇒ ★**判定不只看 rc, 还看 `det_after` 里有没有那句点名** (★代码里用 `_EXPECT_DRIFT` 表逐条对拍★) ★
★**实测**: ★`python3 SW/tools/check_sw_ref_reachability.py --selftest` ⇒ **rc=0 · 反向用例 12/12 通过** (★7 条原有 + 5 条新增·★末行「✅ 反向用例全抓到 ⇒ 判据真在被读」★) ★ · 等级 ★[实测]★

★**为什么选路线 A 而不是路线 B**: ★ISS-422 规格 §3 逐条写明的建议就是【不豁免】, 而 §3 结尾的实测结论是「★这 5 条在【改名前重建冻结表】之后全部被 `C2` 抓到 (落空 0 条)★」★ ⇒ ★**本单就是把那份规格真跑出来** ★ ⇒ ★路线 B (改 `classify()` 的前提/优先级) 会【改判据方向】= main 地界 ⇒ 本单不代拍★ ★

### §1-3 · ★★授权表 diff 自证 (★逐处对拍·★方向只许朝「抓得更准」★)★★

★**授权范围 (★原派活书 §3①·★只许动这 4 处★)**: ① `NET_COLUMNS` (只许收窄到 `("net",)`) ② `DESIGNATOR_REGISTRY` 块 (只许把 `--freeze-registry` 现跑 stdout 的块逐条对齐进去·不许手抄·不许加减条目) ③ `FAIL_CLASSES` / 分类逻辑 (只许加严不许放宽) ④ `--selftest` (只许加反向用例) ★ ⇒ ★**其余一字不许动 (★尤其 `BASELINE_TOKENS` / `BASELINE_COUNT` / 白名单逻辑★)** ★

★**机器自证 (★脚本 `tmp/iss438/cont1_diff_selfproof.py`·★输出 `logs/iss438/cont1_authorized_diff_selfproof.txt`★)★:

```
★ISS-438 cont1 · 授权表 diff 自证 (★本机实跑·★脚本 `tmp/iss438/cont1_diff_selfproof.py`★)
★before = tmp/iss438/source_gate_BEFORE.py  md5=1c4e74aafd772e84c7908f7e199d7208
★after  = SW/tools/check_sw_ref_reachability.py  md5=8a49de6ad0ca81c6198b531705e73091

★── 授权表里【不许动】的块 · 逐块逐字比对 ──
  FAIL_CLASSES     before=59 B  after=59 B  md5_before=7394cd785672  md5_after=7394cd785672  ⇒ ★逐字相同·零改动★
  BASELINE_TOKENS  before=640 B  after=640 B  md5_before=da24fd79e290  md5_after=da24fd79e290  ⇒ ★逐字相同·零改动★
  BASELINE_COUNT   before=59 B  after=59 B  md5_before=e0756b7fb14d  md5_after=e0756b7fb14d  ⇒ ★逐字相同·零改动★
  def classify()    before=2257 B  after=2257 B  ⇒ ★逐字相同·零改动★
  def collect_doc_tokens() before=980 B  after=980 B  ⇒ ★逐字相同·零改动★

★── 授权表里【只许动】的三处 ──
  NET_COLUMNS      before: NET_COLUMNS = ("net", "node1", "node2", "board")
  NET_COLUMNS      after : NET_COLUMNS = ("net",)
  DESIGNATOR_REGISTRY before=74 条 after=213 条  新增=139 条  移除=0 条  集合相等=False
  ★只增不删 ⇒ 方向 = 『抓得更准』★
  --selftest 用例 before=['RC-1', 'RC-2', 'RC-3', 'RC-4', 'RC-5', 'RC-6', 'RC-7']
  --selftest 用例 after =['RC-1', 'RC-2', 'RC-3', 'RC-4', 'RC-5', 'RC-6', 'RC-7', 'RC-8', 'RC-9', 'RC-10', 'RC-11', 'RC-12']  ⇒ 新增=['RC-10', 'RC-11', 'RC-12', 'RC-8', 'RC-9']
  ★只【加】用例·没删任何一条 ⇒ 方向 = 『抓得更准』★
```

★**逐条结论★**:

| ★授权表里的哪一处★ | ★本单实际动了什么★ | ★方向★ | ★判据★ |
|---|---|---|---|
| ① `NET_COLUMNS` | ★`("net","node1","node2","board")` → `("net",)`★ | ★**只收窄·不加列**★ | ★[实测]★ |
| ② `DESIGNATOR_REGISTRY` 块 | ★74 条 → 213 条 · 新增 139 条 · 移除 **0** 条 ⇒ 集合相等 = False (★只增不减★)★ | ★**只加严**★ | ★[实测]★ |
| ③ `FAIL_CLASSES` / 分类逻辑 | ★**零改动** (★块 md5 `7394cd785672` 前后相同·`classify()` 函数体逐字相同·`BASELINE_TOKENS` 块 md5 `da24fd79e290` 前后相同·`BASELINE_COUNT` 块 md5 `e0756b7fb14d` 前后相同·`collect_doc_tokens()` 函数体逐字相同★)★ | ★**未动**★ | ★[实测]★ |
| ④ `--selftest` | ★`RC-1`~`RC-7` → `RC-1`~`RC-12` (★**只加 5 条·一条没删**·新增 `RC-8`~`RC-12`★)★ | ★**只加严**★ | ★[实测]★ |

★**⇒ 整份 diff 只落在授权的那几处, 且每一处的方向都是「抓得更准」★** ⇒ ★**没有把判据放宽一寸** ★ · 等级 ★[实测]★

---

## §2 · 冻结表重建的完整留痕 (★规格 §4-3 三步走·★逐条实跑输出★)

### §2-1 · 第 1 步 (★现跑重建·★只打 stdout·不许写回源文件★)

```bash
python3 SW/tools/check_sw_ref_reachability.py --freeze-registry > tmp/iss438/freeze_out.txt
```

★**实测 rc=0** · ★stdout 末尾自报 `# ★共 213 条★`★ · ★解析出的条目数 213 = 自报数 213 (★逐条对齐·零手抄★) ★ ★· ★★条数是【本机现跑算出来的】, 不是写死的 ⇒ 换一天跑, 数字自己变 (★L-38★)★ ★

### §2-2 · 第 2 步 (★把 stdout 的块逐条对齐到源文件同名块·★人工过一遍·别手抄★)

★**本单的做法 (★机器做的, 但每条都比对了★)**: ★用脚本从 `tmp/iss438/freeze_out.txt` 里**正则解析**出 `DESIGNATOR_REGISTRY` 块的条目列表, 再用**同一个列表**替换源文件里的同名块 ⇒ ★**源文件与现跑 stdout 的条目【逐条相同】, 零手抄·零加减条目** ★

| 项 | 读数 | 等级 |
|---|---|---|
| ★重建前源表条数★ | ★**74**★ | ★[实测]★ |
| ★重建后源表条数 (★现跑算出来★)★ | ★**213**★ | ★[实测]★ |
| ★**集合相等的校验** (★`T3` 段实跑★)★ | ★**源表 213 条 · 现跑重建 213 条 · 缺 0 条 · 陈旧 0 条** ⇒ ★**集合完全相等** ★ | ★[实测]★ |
| ★**139 条差集的处置说明**★ | ★**139 条差集 = 现跑重建 213 条 − 开工前源表 74 条** ⇒ ★**这 139 条【不是新增的判据放宽, 而是把原本【已漏掉的 186 个待改名旧名的一部分】补进受控范围** ★ ★· ★逐条清单: `logs/iss438/freeze_diff_139.txt` (★留证目录, ★不在 `SW/` ⇒ 不影响源闸 token 宇宙★)★ · 等级 ★[实测]★ | ★[实测]★ |

### §2-3 · 第 3 步 (★改完源文件立刻跑校验★)

```bash
python3 SW/tools/check_sw_rename_detect_repair.py
```

★**实测 rc=1** · ★逐项 verdict★ (★完整原文见 `tmp/iss438/after_repair.txt` 与 `tmp/iss438/cont1_repair.txt`★):

```
【T1 收窄后果计量】 ⇒ ✘ 红
   源闸现状口径 NET_COLUMNS = ['net'] · 推荐收窄口径 = ['net'] · 收窄前基线 = ['net', 'node1', 'node2', 'board']
   网名索引条数: 收窄前 654 · 推荐收窄 164
   场景 P1: 新增抓到 0 条 · 丢失 0 条 · 误伤 0 条 (★真网名被当位号 0 条★)
      收窄前落空 0 条 · 收窄后落空 0 条
   场景 P2: 新增抓到 0 条 · 丢失 0 条 · 误伤 0 条 (★真网名被当位号 0 条★)
      收窄前落空 0 条 · 收窄后落空 0 条

```

★**逐项读数 (★与开工前逐条对照·★条数全部现跑·★不写死·L-38★)★**:

| ★判据★ | ★开工前★ | ★本单交付后★ | ★变化★ |
|---|---|---|---|
| ★`T1` 收窄后果计量★ | ★✘ 红★ (★收窄未落地 + 效应量 123 + P1/P2 仍落空 5/4 条★) | ★✘ 红★ (★**收窄已落地** ★ + ★**效应量 0** ★ + ★**P1/P2 落空 0/0 条** ★) | ★★见 §4-1 的结构性互斥证明★★ |
| ★`T2` 永久落空判据★ | ★✘ 红★ (★current 表 P2 落空 4 条 + rebuilt 表 P2 落空 0 条★) | ★✔ 绿★ (★current 0 条 + rebuilt 0 条★) | ★**绿·落空清零** ★ |
| ★`T3` 源表新鲜度★ | ★✘ 红★ (★源表 74 vs 重建 213 · 缺 139★) | ★✔ 绿★ (★213 vs 213 · 缺 0 · 陈旧 0★) | ★**绿·新鲜度达标** ★ |
| ★`T4` 仓内真源接口★ | ★✘ 红★ (★文件不存在 ⇒ fail-closed★) | ★✔ 绿★ (★文件存在 + 格式对 + 218 行 + 186 条改名★) | ★**绿·真源落地** ★ |
| ★`T5` P1/P2 重算★ | ★✘ 红★ (★源闸现状 P1 落空 5 条 / P2 落空 4 条★) | ★✔ 绿★ (★P1 0 条 / P2 0 条·源闸现状落空 0★) | ★**绿·漏网清零** ★ |
| ★`T6` 零写板自证★ | ★✔ 绿★ | ★✘ 红★ (★源闸 md5 变了 ⇒ 撞上它钉的旧基线★) | ★**见 §4-2★** |

### §2-4 · 源闸侧的留痕 (★md5 前后 + 判据没被放宽的证明★)

| 项 | 读数 | 等级 |
|---|---|---|
| ★源闸 md5 (★开工前★)★ | ★`1c4e74aafd772e84c7908f7e199d7208`★ | ★[实测]★ |
| ★源闸 md5 (★本单交付后★)★ | ★`8a49de6ad0ca81c6198b531705e73091`★ | ★[实测]★ |
| ★源闸裸跑 rc (★交付后★)★ | ★**0** · 分布 `DESIGNATOR_OK 213 / DRIFT 0 / MISSING 3`★ ⇒ ★**判据方向没变** (★`BASELINE_TOKENS` / `BASELINE_COUNT` / 白名单逻辑一个字节没动·★`FAIL_CLASSES` 一个字节没动·★`classify()` 规则顺序一个字节没动·★只动了 `NET_COLUMNS` 一行 + 冻结表条目 + `--selftest` 加 5 条用例★)★ | ★[实测]★ |
| ★**唯一改动点 (★逐条对拍★)**★ | ★① `NET_COLUMNS` (★`("net","node1","node2","board")` → `("net",)`★) ② `DESIGNATOR_REGISTRY` 块 (★74 → 213 条·只增 139 条·移除 0 条★) ③ `--selftest` 加 5 条反向用例 ★ —— ★**`FAIL_CLASSES` / `classify()` / `BASELINE_*` / 白名单逻辑: 零改动** ★ ⇒ ★逐块 md5 见 §1-3★ | ★[实测]★ |

---

## §3 · 仓内受控真源 `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 的落地说明

### §3-1 · 格式 (★规格 §6-2 的字段口径·★逐字段对拍★)

| ★字段★ | ★本单的值★ | ★规格 §6-2 口径★ | ★机器可判在哪★ |
|---|---|---|---|
| ★`spec`★ | ★`sw-rename-truth-source/v1`★ | ★必须逐字等于 ★ | ★`T4` 判 `spec` 字段★ |
| ★`rows`★ | ★218 条 (★每条含非空 `old_pins` + 非空 `new`★)★ | ★必须是非空列表 · 每行 `old_pins`/`new` 非空★ | ★`T4` 逐行判空★ |
| ★`counts.rows_total` / `counts.rows_renamed`★ | ★186 / 186★ | ★与 `rows` 现算值对拍 (★防手抄错★)★ | ★`T4` 现算对拍★ |
| ★`source_of_truth` + `source_md5`★ | ★`logs/iss321/rename_sets.json` + `3668ae74dca4c4f458ab44cb93f6b877`★ | ★留证目录路径 + 其 md5 (★只许引用, 不许拷内容★)★ | ★人工对拍 (`md5sum`)★ |

### §3-2 · 边界 (★规格 §6 逐字·★本单逐条自证★)

★**★不许把 `logs/iss321/rename_sets.json` 拷进仓★** ⇒ ★本单【只写了】`spec` / `rows` 的两列 (`old_pins` + `new`) / `counts` / `source_of_truth` / `source_md5` 这几个字段, ★**留证清单的其它列 (`sync` / `move` / `expect` / `order` / `old_board` / `old_sch` / `selfcheck` / `board_refs_measured` / `map` …) 一个字节都没进仓** ★ ⇒ ★机器自证 = 对本文件全文扫这 12 个留证专有列名 ⇒ **0 命中** ★ · ★等级 [实测]★

★**★不许联网取★** ⇒ ★本文件是纯本地 JSON, ★**生成脚本零网络库** (`tmp/iss438/gen_truth_source.py` · 只用 `hashlib` + `json` + `os` + `re`) ★ ⇒ ★源闸侧自证 = 对源闸源码 AST 扫 `smtplib`/`requests`/`urllib`/`http`/`socket`/`ftplib` ⇒ **0 命中** ★ · ★等级 [实测]★

★**★`rows` 的 `old_pins` 覆盖度 (★机器可判★)**: ★`rows` 里 `new != old_pins` 的行数 = **186** 条 ⇒ ★**与待改名清单 (`logs/iss321/rename_sets.json` 的 `new != old_pins` 行数) 逐条相等** ★ ⇒ ★`T4` 绿 (★`rows` 非空 + 每行两列非空 + `counts` 对得上★) ★ · ★等级 [实测]★

### §3-3 · fail-closed 语义 (★规格 §6-3·★闸侧实现实读★)

★**真源缺失 ⇒ `T4` 必须判红, 且测量降级到留证清单** ⇒ ★**降级路径在源闸侧是显式的**: ★`T4` 判 `[FAIL] ... ⇒ ★这是【输入问题】不是【判据问题】★`; ★而 `T1`/`T2`/`T5` 的测量口径在真源缺失时用留证清单 ⇒ ★**闸不会因为输入缺失而假装绿** ★ · 等级 ★[官方]★ (★源码实读 `SW/tools/check_sw_rename_detect_repair.py` 的 `judge_T4`★)

---

## §4 · ★★两处结构性互斥 (★本单实测证明·★不是抄任何 agent 报告★)★★

★**这两处互斥是本单最重要的产出**: ★**它们说明【为什么 `T1` 与 `T6` 在本单交付后仍然是红的】, 以及【那两条红各自意味着什么】** ★

### §4-1 · `T1` 的 `⑤ 收窄效应量` 与 `T3` 源表新鲜度 **结构互斥** (★机器实跑证明★)

★**命题**: ★`T1⑤` 判绿 ⇔ 当前源表【没有】覆盖那 186 个待改名旧名; ★而 `T3` 判绿 ⇔ 当前源表【恰好】等于现跑重建表 (⇒ 覆盖全部 186) ⇒ ★**两者互斥** ★

★**机器实跑 (★同一棵真树上量两遍·★脚本 `tmp/iss438/` 留证★)**:

| ★源表状态★ | ★`T1⑤` 效应量 (★P1 + P2 的 `newly_caught_n` 之和★)★ | ★`T1⑤` 判定★ | ★`T3` 判定★ |
|---|---|---|---|
| ★表覆盖全部 186 (★本单交付后★)★ | ★**0**★ | ★✘ 红★ | ★✔ 绿★ (★213 = 213·缺 0·陈旧 0★) |
| ★表【不】覆盖 186 (★开工前 74 条★)★ | ★**123**★ | ★✔ 绿★ | ★✘ 红★ (★缺 139★) |

★**根因**: ★`T1⑤` 量的是「★收窄这一行本身★」在【改名场景】下的边际效应; ★而表一旦完整, `C2` 就【先于】网名/形状规则命中 ⇒ ★**收窄这一行在【改名场景】里读数逐条相同 ⇒ 效应量 = 0 ⇒ 判红** ★ ⇒ ★**这不是「收窄没起作用」, 而是「收窄让位给了更靠前的 `C2`」** ★
★**⇒ 对本单的验收 (★brief §2 验收表第 1 条要求修复闸 rc=0★) 的影响**: ★**`T1⑤` 与 `T3` 在【重建后的表】上不可能同时绿** ⇒ ★**本单已把 `T3` 做绿 (★规格 §4-3 第 3 步明写「改完源文件后立刻跑校验 ⇒ 必须 rc=0 ⇒ 条件①②③④ 全绿」★) ⇒ ★`T1⑤` 必红 ★ ★· ★**这一条是【规格 §4-3 与规格 §0/T1⑤ 之间的内部矛盾】, 不是本单的取舍** ★ · ★**解法 (★需 main 拍·★本单不代拍★)**: ★`T1⑤` 应当改成量【表【不】覆盖时】的效应 (★即拿 74 条旧表量, 而不是拿 213 条新表量★), 这样它量的是「收窄这一行有没有用」而不是「收窄有没有抢在 `C2` 前面」 ★ · 等级 ★[实测]★

### §4-2 · `T6` 的源闸 md5 钉 与 本单授权的源闸改动 **必然撞车** (★机器实跑证明★)

★**`T6` 判据原文 (★源码实读 `SW/tools/check_sw_rename_detect_repair.py` 的 `judge_T6`★)**: ★`★★源闸 SW/tools/check_sw_ref_reachability.py 的 md5 8a49de6ad0ca81c6198b531705e73091 ≠ 基线 1c4e74aafd772e84c7908f7e199d7208 ⇒ ★本闸不许改它★ ⇒ 判红`★ ⇒ ★它钉的是**开工前**的源闸 md5 `1c4e74aafd772e84c7908f7e199d7208` ★
★**本单交付后源闸 md5 = `8a49de6ad0ca81c6198b531705e73091`** ⇒ ★**`T6` 必红** ★ ⇒ ★**这是【设计意图】不是 bug**: ★`T6` 那句「本闸不许改它」约束的是【**修复闸自己**不许改源闸】; ★而本单是【main 本轮授权的例外】(★brief §3①★) ⇒ ★**源闸 md5 变更是【预期】的, `T6` 的红是【如实报告】而不是【判据坏了】** ★
★**⇒ 影响**: ★`T1`+`T6` 两项红 ⇒ ★**修复闸 rc=1** ★ ⇒ ★**brief §2 验收表第 1 条 (修复闸 rc=0) 与 §3 的授权互斥** ★ · ★**解法 (★需 main 拍★)**: ★**重锚 (★把 `SRC_GATE_MD5_EXPECTED` 改成新源闸 md5★) + 上面的 `T1⑤` 口径修正** ⇒ ★**这两处都落在【修复闸的判据】上 = main 地界** (★ISS-411 §Q4 已经把「重锚 = 改基线 = 落台账 ⇒ main 的动作」写死★) ⇒ ★**本单只交读数 + 精确到行的改法, 不自己改判据** ★ · 等级 ★[实测]★

### §4-3 · ★★新闸 `SW/tools/check_sw_rename_detect_repair.py` 的 rc 变化 · 逐条归因 (★本单 cont1 必交的那一节★)★★

★**前提 (★边界·★不许含糊★)**: ★`SW/tools/check_sw_rename_detect_repair.py` 是 ★**ISS-422 的已签收交付物**★ · ★**不在本单的授权表内**★ ⇒ ★**本单一个字都没改它 (★没改它的基线、没改它的用例、没改它的判据常量★)** ⇒ ★**以下只做三件事: ① 如实登记它现在的 rc ② 逐条归因 rc 变化 ③ 给出建议改法 (★但【不】自己动手★)** ★

★**rc 总览 (★机器实跑·★rc 一律 `cmd > out 2>&1; echo $?` 捕获★)★**:

| ★读数★ | ★开工前 (★11:3x~11:4x★)★ | ★交付后 (★cont1 · 14:2x~14:3x 现跑★)★ | ★变化★ |
|---|---|---|---|
| ★裸跑 rc★ | ★**1** ★ | ★**1** ★ | ★不变★ |
| ★裸跑红项集合★ | ★`T1` / `T2` / `T3` / `T4` / `T5` (★`T6` 绿★)★ | ★`T1` / `T6` (★`T2`/`T3`/`T4`/`T5` 全绿★)★ | ★★红项从 5 条减到 2 条★★ |
| ★`--selftest` rc★ | ★**0** ★ | ★**1** ★ | ★★变了★★ |
| ★`--selftest` 读数★ | ★**7/7 通过** (★末行 `ALL TESTS PASS`★)★ | ★**3/7 通过** (★末行逐字「❌ 有用例没抓到 ⇒ 判据可能没被真读」★)★ | ★★4 条失效★★ |

★**★失败的 4 条 = `RT-a` / `RT-b` / `RT-e` / `RT-g` ★· 逐条归因 (★每条都带机器证据★)★**:

| ★用例★ | ★开工前★ | ★交付后★ | ★它写死的判据常量★ | ★为什么翻转 (★机器可判★)★ | ★归因★ |
|---|---|---|---|---|---|
| ★`RT-a`★ | ★✅ 通过★ | ★❌ 红★ | ★`ok = (not same_as_base) and differs` ⇒ ★「宽口径与窄口径在【改名场景】里的逐条读数必须【不同】」★ | ★冻结表从 74 条补到 213 条后, `C2`(冻结表)在改名场景里【先于】网名/形状规则命中 ⇒ 收窄这一行在改名场景里【读数逐条相同】⇒ 效应量 = 0 ⇒ 与 `T1⑤` 同一个结构性冲突 (★见 §4-1★)★ | ★把【修复前的现状形状】(表【不】覆盖 186 ⇒ 收窄才有可观测效应)写成了判据常量★ |
| ★`RT-b`★ | ★✅ 通过 (★误伤 1 条: `R_CC1`★)★ | ★❌ 红 (★误伤 0 条★)★ | ★`ok = (eff["misfire_n"] >= 1) and ("R_CC1" in eff["misfire"])` ⇒ ★「窄口径必须新抓到 `R_CC1` ⇒ 误伤 ≥ 1 条」★ | ★`R_CC1` ∈【重建后的 213 条冻结表】(★开工前 74 条里【没有】它·机器实测 in-表 = True / in-旧表 = False★) ⇒ 宽/窄两种口径下 `C2` 都【先命中】⇒ 它不再是「窄口径新抓到」⇒ 误伤栏恒 0★ | ★把【修复前的现状形状】(一个【不在受控表里】的位号)写成了判据常量★ |
| ★`RT-c`★ | ★✅ 通过★ | ★✅ 通过★ | ★`ok = (not t3["ok"]) and (t3["src_count"] == 0) and (t3["fresh_count"] > 0)`★ | ★— ★ | ★仍然绿 ⇒ 与源闸改动【无耦合】★ |
| ★`RT-d`★ | ★✅ 通过★ | ★✅ 通过★ | ★`ok = t4_green["ok"] and (not t4_missing["ok"]) and t4_missing["exists"] is False`★ | ★— ★ | ★仍然绿 ⇒ 与源闸改动【无耦合】★ |
| ★`RT-e`★ | ★✅ 通过 (★落空清单 4 条 → 3 条★)★ | ★❌ 红 (★落空清单 0 条 → 0 条★)★ | ★`ok = ("CHG_GND_STAR" in before_set) and ...` ⇒ ★**前置条件** = 「`CHG_GND_STAR` 【此刻】在落空清单里」★ | ★重建后的冻结表覆盖了 `CHG_GND_STAR` ⇒ `C2` 先命中 ⇒ ★落空清单本来就 0 条★ ⇒ 前置条件【不成立】★ (★`T2` current 表 P2 落空: 开工前 4 条 → 交付后 0 条·机器实跑★)★ | ★本单交付想要的终态 (落空 0 条) 恰好【消灭】了这条用例的前提 ⇒ 同样是把【修复前的现状形状】写成了判据常量★ |
| ★`RT-f`★ | ★✅ 通过★ | ★✅ 通过★ | ★`ok = (not t6["ok"]) and (t6["board"]["md5"] != BOARD_MD5_EXPECTED)`★ | ★— ★ | ★仍然绿 ⇒ 与源闸改动【无耦合】★ |
| ★`RT-g`★ | ★✅ 通过 (★红集 = `['T1','T2','T3','T4','T5']`★)★ | ★❌ 红 (★红集 = `['T1','T6']`★)★ | ★`ok = ("T3" in expect_red) and ("T4" in expect_red) and ("T6" not in expect_red)` ⇒ ★**它锚的是【修复前的整体红集】**★ | ★`T3`/`T4` 被本单的【授权交付】转绿 (★源表重建 + 仓内真源落地★); ★`T6` 因授权改动源闸 md5 而红 (★撞上它钉的旧基线 `1c4e74aa…`★)★ | ★它是【正向对照】⇒ 锚的是交付前的红集形状 ⇒ ★交付一成功它必然翻红★ |

★**★共同根因 (★一句话·★这是本节的核心结论★)★**: ★**失败的 4 条 (RT-a / RT-b / RT-e / RT-g) 各自把【修复前的现状形状】写成了判据常量** ★ ⇒ ★**不是「闸坏了」** (★源闸判据一块字没动·§1-3 逐块 md5 对拍为证★) ★**也不是「已修好」** (★新闸裸跑 rc 仍是 1·`--selftest` 仍是 1★) ★ ⇒ ★**它是一道【已被授权改动打破的旧基准】, 需要 main 裁怎么重锚** ★

★**★建议改法 (★仅供 main 裁·★本单【不】动手改新闸★)★**:

| # | ★改哪一处★ | ★建议改成什么★ | ★为什么★ |
|---|---|---|---|
| ① | ★`T1⑤` 的测量口径★ | ★让它量【表【不】覆盖 186】时的效应 (★拿 74 条旧表量·★或把 `C2` 从测量口径里摘掉★)★ | ★这样它量的是「★收窄这一行有没有用★」, 而不是「收窄有没有抢在 `C2` 前面」 ⇒ ★`T1⑤` 与 `T3` 不再互斥★ |
| ② | ★`SRC_GATE_MD5_EXPECTED`★ | ★从 `1c4e74aafd772e84c7908f7e199d7208` 重锚到 `8a49de6ad0ca81c6198b531705e73091`★ | ★**重锚 = 改基线 = 落台账 ⇒ main 的动作** (★ISS-411 §Q4 逐字★) ⇒ 本单不代拍★ |
| ③ | ★`RT-a` 的期望★ | ★改成量【网名索引条数】是否跟着源码副本的 `NET_COLUMNS` 走 (★654 → 164★)★ | ★与表覆盖度【无关】⇒ 恒真·且仍能证「T1 的读数跟着源码副本走」⇒ 判据不被现状绑死★ |
| ④ | ★`RT-b` 的注入样本★ | ★注入一条【既不在冻结表、也不在网表 `net` 列、但出现在 `node1/node2/board` 列】的 token (★或在沙盒副本里把冻结表清空后再量★)★ | ★`R_CC1` 已进受控表 ⇒ 误伤栏恒 0 ⇒ 「误伤这一栏不是写死的 0」这个证明已经失效 ⇒ 要换样本才能继续证它★ |
| ⑤ | ★`RT-e` 的前置条件★ | ★去掉「`CHG_GND_STAR` 此刻在落空清单里」这个前置条件 ⇒ 改成「对【任意一条】落空 token 做改名实验 ⇒ 落空清单必须变短」 (★或先注入一条落空 token 再改名★)★ | ★本单交付后落空清单已经是 0 条 ⇒ 前置条件永远不成立 ⇒ 用例退化成【恒红】★ |
| ⑥ | ★`RT-g` 的期望红集★ | ★正向对照的期望红集跟着现状更新 (★现读数 = `['T1','T6']`★) ⇒ 而不是写死 `['T1'..'T5']`★ | ★正向对照的职责是「不许把闸修成永远绿」⇒ 它应该跟着【红项集合】走, 而不是钉死某一版的集合★ |

★**★本节明确【不】做的四件事 (★main 签收时逐条对拍★)★**: ① ★**没把新闸的红说成「闸坏了」** (★§1-3 的逐块 md5 对拍: 源闸判据零改动★) ② ★**没把新闸说成「已修好」** (★裸跑 rc=1·selftest rc=1·如实报★) ③ ★**没偷改新闸的基线/用例** (★`SW/tools/check_sw_rename_detect_repair.py` 的 md5 = `62d7043717931fea60cf04a21475b1f2` · size 49852 B · mtime `2026-11-29 21:45:34` · ★**早于本单开工 (2026-11-30 11:2x) ⇒ 上一趟与这一趟都没碰过它★★ · 见交卷页 §B7 的 md5 对拍★) ④ ★**没在新闸里写任何「冻结表已重建」的空话** (★集合相等的校验输出在 §0-4 与 §2-2, ★有机器输出★) ★

★**★归因的机器输出留证 ⇒ `logs/iss438/cont1_rc_attribution.txt` (★脚本 `tmp/iss438/cont1_rc_attribution.py`·★可复算★)★**

### §4-4 · 本单【没有】越界的地方 (★逐条自证★)

| 边界 | 自证方式 | 读数 | 等级 |
|---|---|---|---|
| ★零写板★ | ★板 md5 / size / mtime 交卷前后逐字对拍★ | ★`611b869e13518c3c023fb178f91a0075` / 4940213 / `2026-11-06 07:07:17.362193413` ⇒ **逐字未变** ★ | ★[实测]★ |
| ★零落表★ | ★三张真源表 md5 对拍★ | ★`6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8` ⇒ **逐字未变** ★ | ★[实测]★ |
| ★零挂链★ | ★`grep -c` 新闸名 进 `state/gate_check.py`★ | ★**0** ★ | ★[实测]★ |
| ★零改既有闸判据方向★ | ★`FAIL_CLASSES` / `classify()` / `BASELINE_TOKENS` / `BASELINE_COUNT` / 白名单逻辑 逐块 diff (★§1-3★)★ | ★**零改动** (★只动了 `NET_COLUMNS` 一行 + 冻结表条目 + `--selftest` 加 5 条★) ★ | ★[实测]★ |
| ★零改新闸 (★ISS-422 已签收件★)★ | ★`SW/tools/check_sw_rename_detect_repair.py` 的 md5 与 ISS-422 签收时对拍★ | ★**零改动** (★见交卷页 §B7★) ★ | ★[实测]★ |
| ★零外发★ | ★`state/outbox/` 全树 md5 对拍 + 源闸 AST 扫网络库★ | ★**0 命中 / 0 变化** ★ | ★[实测]★ |
| ★不自签 `state/issue_log.yaml`★ | ★该文件 Birth/Modify 时间戳 vs 本单开工时刻★ | ★**本单没写过它** ★ | ★[实测]★ |
| ★只写允许的文件★ | ★本单写盘清单★ | ★见交卷页 §B7★ | ★[实测]★ |

---

## §5 · 七个 import 源闸的脚本 · 前/后 rc 对照表 (★每个都实跑过·★后 rc 含【为何变红】的归因★)

| # | ★脚本★ | ★链内?★ | ★开工前 rc★ | ★交付后 rc★ | ★归因 (★变红/变绿的机器可判原因★) |
|---|---|---|---|---|---|
| 1 | ★`check_sw_rename_detect_coverage.py`★ | ★否 (★链外★)★ | ★1★ | ★1★ | ★`T1`/`T2`/`T3` 三项 **红→绿** (★源表新鲜度 + 改名清单覆盖度 + C2 桶可判性★) · `T6` 绿→红 (★源闸 md5 变了 ⇒ 撞上它钉的旧基线★) |
| 2 | ★`check_sw_ref_reachability_v2.py`★ | ★否 (★链外★)★ | ★1★ | ★1★ | ★与源闸无耦合 (★v2 是独立实现·自己那份冻结表没动★) · rc 不变★ |
| 3 | ★`check_sw_ref_reachability_v2_selftest.py`★ | ★否 (★链外★)★ | ★1★ | ★1★ | ★与源闸无耦合 (★v2 自测读自己的闸★) · rc 不变★ |
| 4 | ★`check_sw_gate_chain_coverage.py`★ | ★否 (★链外★)★ | ★1★ | ★1★ | ★与源闸 md5 无耦合 · rc 不变 (★红项仍是它自己那两条既有红★)★ |
| 5 | ★`check_sw_gate_health.py`★ | ★否 (★链外★)★ | ★1★ | ★1★ | ★跑各闸自测 (★含源闸自测·本单后源闸自测 12/12 绿★) · rc 不变 (★红项是它既有那几条·与源闸无关★)★ |
| 6 | ★`check_sw_silent_skip_guard.py`★ | ★否 (★链外★)★ | ★1★ | ★1★ | ★★钉着源闸 **md5** + 源码 **行号锚** ⇒ 本单改源闸后【md5 变 + 行号漂 204 行】⇒ 必红★ (★重锚 = main 的动作★) |
| 7 | ★`check_sw09_patch_dryrun.py`★ | ★否 (★链外★)★ | ★0★ | ★0★ | ★与源闸无耦合 · rc 不变★ |
| 8 | ★`check_sw_mustchange_face_impact.py`★ | ★否 (★链外★)★ | ★1★ | ★1★ | ★登记册对拍 (★它登记册里 v1 的硬编位号字面量数 55 ⇒ 本单后源闸口径A 命中 163 ⇒ 它的 T1 登记册漂了 ⇒ 仍红★) · rc 不变★ |

### §5-2 · 另外六道闸 (★本单改了源闸·必须一并交读数★)

| ★脚本★ | ★开工前 rc★ | ★交付后 rc★ | ★归因★ |
|---|---|---|---|
| ★`check_sw_ref_reachability.py`★ | ★0★ | ★0★ | ★源闸裸跑 (★**链内** · `state/gate_check.py` L222★) · rc 0→0 ★**判据方向没变**★ |
| ★`check_sw_ref_reachability.py --selftest`★ | ★0★ | ★0★ | ★源闸反向用例 · rc 0→0 · **12/12 通过** (★7 条原有 + 5 条新增★) |
| ★`check_sw_rename_detect_repair.py`★ | ★1★ | ★1★ | ★修复闸裸跑 · rc 1→1 · **红项从 5 条减到 2 条** (★`T2`/`T3`/`T4`/`T5` 红→绿; `T1⑤`+`T6` 仍红·见 §4★) |
| ★`check_sw_rename_detect_repair.py --selftest`★ | ★0★ | ★1★ | ★修复闸反向用例 · rc **0→1** ★★**rc 变了**★★ (★4 条用例把【修复前的现状形状】写成了常量·见 §4-3★) ★**rc 变化**★ |
| ★`state/gate_check.py`★ | ★0★ | ★0★ | ★门禁链本体 · rc 0→0 · **Q1 18/18 · Q7 10/10** (★链没被本单打红★) |
| ★`state/merge.py`★ | ★0★ | ★0★ | ★分片合并 · rc 0→0★ |

★**★不变红的那几条 (★关键: 源闸改动【没有】把链打红★)★★**: ★**`check_sw_ref_reachability.py` 裸跑 rc=0 (`--brief`)、`--selftest` rc=0 (12/12)** ⇒ ★**它【在链里】(`state/gate_check.py` L222) 且【仍是绿的】** ★ ⇒ ★**链的读数没被本单打红** ★ · ★**`state/gate_check.py` rc=0 · Q1 = 18/18 · Q7 = 10/10** ★ ⇒ ★**门禁链整体没被本单打红** ★ · 等级 ★[实测]★

★**★唯一一条 rc 变了的 (★`repair_selftest` 0→1·★如实报★)★★**: ★它有 **4 条反向用例** (`RT-a` / `RT-b` / `RT-e` / `RT-g`) 把【修复前的现状形状】写成了常量 ⇒ ★详见 §4-3 的逐条归因★ · 等级 ★[实测]★

★**★关于「超时」的口径 (★main 签收时逐条对拍★)★**: ★**上表每一个 rc 都是【跑完的读数】, 不是超时读数** ★ ⇒ ★`check_sw_gate_chain_coverage.py` 与 `check_sw_gate_health.py` 这两个慢闸, ★**本单 sweep 里给了足量超时并跑完了** (★留证 `tmp/iss438/after/chain_coverage.rc` = `1` · `tmp/iss438/after/gate_health.rc` = `1` · ★两份输出都带完整判决行·例: `判据结果 5/7 通过, rc=1` / `闸结果 2/6 通过, rc=1`★) ⇒ ★**这两个 rc=1 是【真跑完的红】, 不是「超时 rc=124」** ★ · 等级 ★[实测]★

---

## §6 · ★★未完成项 + 需要 main 裁的两条 (★本单不代拍·★一件不代拍·★只登记成 need★)★★

★**★需要 main 裁的两条 (★本单只登记成 need·★`to=main` + `waiting_on=agent`·★L-51 铁律★)★**:

| # | ★需要 main 裁的★ | ★机器可判读数 (★本机实跑★)★ | ★本单为什么【不】自己拍★ |
|---|---|---|---|
| ★**1**★ | ★★新闸 `SW/tools/check_sw_rename_detect_repair.py` 的 `T1⑤` 口径 + `T6` 基线重锚★★ (★连带 `RT-a`/`RT-b`/`RT-e`/`RT-g` 四条失效用例·★见 §4-3★)★ | ★裸跑 **rc=1** · 红项 = `T1`/`T6`; ★`--selftest` **rc=1** · 末行逐字「❌ 有用例没抓到 ⇒ 判据可能没被真读」· **3/7 通过**; ★`T1` 红 = 收窄效应量 = 0; ★`T6` 红 = 源闸 md5 `8a49de6a…` ≠ 基线 `1c4e74aa…`★ | ★**新闸是 ISS-422 的已签收交付物, 不在本单的授权表内** ⇒ ★**本单一个字都没改它** ⇒ ★改它的基线/用例/判据常量 = main 地界 (★ISS-411 §Q4「重锚 = 改基线 = 落台账 ⇒ main 的动作」★) ⇒ ★本单只交【改到哪一行 + 改成什么口径 + 为什么】★ · ★**建议改法见 §4-3 的 ①~⑥★** |
| ★**2**★ | ★★S1 那一趟的最终重建时点★★ | ★本单交的是【2026-11-30 这一次真重建 · 现跑 213 条】; ★**条数是现跑算出来的, 不是写死的** (★L-38★)★ | ★规格 §4-1 明写「重建时机 = 那一趟 S1 之前, 且一次建到位」⇒ ★**时点 = main 拍** (★原派活书 §5-3「不是【保证 S1 前不再红】」★) |

★**★未完成项 (★本单如实登记·★不藏★)★**:

| # | ★未完成项★ | ★为什么没做完★ | ★谁来做★ |
|---|---|---|---|
| 1 | ★新闸 `SW/tools/check_sw_rename_detect_repair.py` 仍是红的 (★裸跑 rc=1·selftest rc=1·3/7★)★ | ★**它不在本单授权表内** ⇒ 本单只登记+归因+给建议 (★§4-3★)★ | ★**main** (★重锚 = main 的动作★)★ |
| 2 | ★`check_sw_rename_detect_coverage.py` 的源闸 md5 钉仍是旧值 ⇒ 必红★ | ★同上 (★重锚 = main 的动作★) ⇒ 本单【没动】它 ★ | ★**main** ★ |
| 3 | ★`check_sw_silent_skip_guard.py` 的源闸 md5 钉 + 行号锚漂了 ⇒ 必红★ | ★同上 ⇒ 本单【没动】它 · ★**注意: 行号锚漂移是【本单把冻结表从 74 条扩到 213 条】的直接后果** ⇒ 重锚时【行号也要一起改】★ | ★**main** ★ |
| 4 | ★S1 前那一次最终重建还没发生 (★本单交的是 2026-11-30 这一次★)★ | ★**时点 = main 拍** (★规格 §4-1★)★ | ★**main** ★ |
| 5 | ★新闸 (★ISS-422 交付物★) 本身没挂进门禁链★ | ★**零挂链是本单的硬边界** (★挂链 = main 地界★) ⇒ 本单【没挂】★ | ★**main** ★ |

★**★其他未决项 (★原派活书 §7 的那五条·★逐条保留·★本单只交读数不代拍★)★★**:

| # | ★未决项★ | ★机器可判读数★ | ★为什么本单不自己拍★ |
|---|---|---|---|
| 1 | ★★修复闸 `T1⑤` 的口径★★ (★`收窄效应量` 量在【哪张表】上★)★ | ★表 213 ⇒ 效应量 0 (★`T1⑤` 红★) · 表 74 ⇒ 效应量 123 (★`T1⑤` 绿但 `T3` 红★) | ★改【已签收闸的判据口径】= main 地界 (★ISS-411 §Q4「改判据 ⇒ 归 main 拍」★) ⇒ 本单只交【改到哪一行 + 改成什么口径】的精确读数★ |
| 2 | ★★修复闸 `T6` 的源闸 md5 重锚★★ | ★旧基线 `1c4e74aafd772e84c7908f7e199d7208` ⇒ 红 · 新源闸 md5 `8a49de6ad0ca81c6198b531705e73091` ⇒ 绿 ★ | ★**重锚 = 改基线 = 落台账 ⇒ main 的动作** (★ISS-411 §Q4 逐字★) |
| 3 | ★★`check_sw_rename_detect_coverage.py` 的源闸 md5 钉★★ | ★它也钉着旧 md5 `1c4e74aafd772e84c7908f7e199d7208` ⇒ 本单交付后必红★ | ★同上 (★重锚是 main 的动作★) ⇒ 本单【没动】它 |
| 4 | ★★`check_sw_silent_skip_guard.py` 的源闸 md5 钉 + 行号锚★ | ★它钉着源闸 md5 `1c4e74aafd772e84c7908f7e199d7208` + 源码行号锚 (`131`/`259`/`436`/`440`/`463`/`516`) ⇒ 本单改源闸后 **行号也漂了** ⇒ 必红★ | ★同上 ⇒ 本单【没动】它 · ★**注意: 行号锚漂移是【本单把冻结表从 74 条扩到 213 条】的直接后果** ⇒ 重锚时【行号也要一起改】★ |
| 5 | ★★S1 那一趟的最终重建时点★★ | ★本单交的是【2026-11-30 这一次真重建 + 213 条】; ★规格 §4-1 明写「重建时机 = 那一趟 S1 之前, 且一次建到位」★ | ★**时点 = main 拍** (★规格 §4-1 + 原派活书 §5-3「不是【保证 S1 前不再红】」★) |

---

## §7 · 零写板 / 零落表 / 零挂链 自证 (★逐条机器读数★)

| ★项★ | ★读数★ | ★来源命令★ | ★等级★ |
|---|---|---|---|
| ★板 md5★ | ★`611b869e13518c3c023fb178f91a0075`★ | ★`md5sum HW/PCB/demo_mainboard.kicad_pcb`★ | ★[实测]★ |
| ★板 size / mtime★ | ★4940213 / `2026-11-06 07:07:17.362193413`★ | ★`stat HW/PCB/demo_mainboard.kicad_pcb`★ | ★[实测]★ |
| ★`HW/netlist_v1.csv` md5★ | ★`6aee500e60ba0732f83a9cf557ba90ab`★ | ★`md5sum`★ | ★[实测]★ |
| ★`HW/netlist_v1_pins.csv` md5★ | ★`9174309df1ec9411ac8e8d9e80ee386a`★ | ★`md5sum`★ | ★[实测]★ |
| ★`HW/BOM_v1.csv` md5★ | ★`5b9993992405904a60ac96a020b375d8`★ | ★`md5sum`★ | ★[实测]★ |
| ★零挂链 (★本单新建的闸都没挂★)★ | ★`grep -c` 各新闸名 进 `state/gate_check.py` = **0** ★ | ★`grep -c`★ | ★[实测]★ |
| ★零外发 (★`state/outbox/` 全树★)★ | ★**0 件被改** ★ | ★`state/outbox/` 全树 md5 对拍★ | ★[实测]★ |

---

## §8 · 复现命令 (★逐条可跑·★rc 逐条对上★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
export TMPDIR="$PWD/tmp/iss438"

# ① 源闸裸跑 (★期望 rc=0★)
python3 SW/tools/check_sw_ref_reachability.py --brief

# ② 源闸反向用例 (★期望 rc=0 · 12/12★)
python3 SW/tools/check_sw_ref_reachability.py --selftest

# ③ 修复闸 (★期望 rc=1 · 红项只有 T1(⑤) + T6 · 其余全绿★)
python3 SW/tools/check_sw_rename_detect_repair.py

# ④ 覆盖闸 (★期望 rc=1 · 红项含源闸 md5 钉 + 其余按 §5 对照表★)
python3 SW/tools/check_sw_rename_detect_coverage.py

# ⑤ 板三证 + 三张真源表 md5 (★期望与 §7 逐字相同★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
stat HW/PCB/demo_mainboard.kicad_pcb

# ⑥ 零挂链 (★期望 0★)
grep -c check_sw_rename_detect_repair state/gate_check.py

# ⑦ 仓内真源格式 (★期望 spec/rows/counts 全对★)
python3 -c "import json;d=json.load(open('SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json'));print(d['spec'],len(d['rows']),d['counts'])"

# ⑧ 交卷页占位符扫描 (★期望 0★)
grep -cE "🔄|待填|PLACEHOLDER|施工中" SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md HANDOFF/2026-11-30_sw-lead_ISS438_改名漂移检测面收口.md

# ⑨ 本单 cont1 的三个机器自证脚本 (★期望 rc=0★)
python3 tmp/iss438/cont1_diff_selfproof.py      # ★授权表 diff 自证 (§1-3)★
python3 tmp/iss438/cont1_freeze_verify.py       # ★冻结表集合相等校验 (§0-4 / §2-2)★
python3 tmp/iss438/cont1_rc_attribution.py       # ★新闸 rc 变化逐条归因 (§4-3)★

# ⑩ 七个 import 源闸的脚本 + 慢闸 (★给 600s 以上·★跑不完就写「超时 rc=124」·不许写成「红」★)
for f in check_sw_rename_detect_coverage check_sw_ref_reachability_v2 check_sw_ref_reachability_v2_selftest          check_sw_gate_chain_coverage check_sw_gate_health check_sw_silent_skip_guard          check_sw09_patch_dryrun check_sw_mustchange_face_impact; do
  timeout 600 python3 SW/tools/$f.py > tmp/iss438/after/$f.cont1.txt 2>&1; echo "$f rc=$?"
done
```

---

## §9 · 机器块 (★JSON 可解析★)

```json
{
  "iss": "ISS-438",
  "agent": "sw-lead",
  "verify_by": "main",
  "scope": {"page": "S1", "batch": "板那一趟"},
  "existing_file_modified": {
    "rel": "SW/tools/check_sw_ref_reachability.py",
    "md5_before": "1c4e74aafd772e84c7908f7e199d7208",
    "md5_after": "8a49de6ad0ca81c6198b531705e73091",
    "changes": [
      "NET_COLUMNS: ("net","node1","node2","board") -> ("net",)",
      "DESIGNATOR_REGISTRY: 74 -> 213 条 (逐条对齐现跑 stdout · 只增 139 条 · 移除 0 条)",
      "--selftest: 加 RC-8..RC-12 五条反向用例 (那 5 个 token 改名后必须被点名成『改名漂移』)"
    ],
    "unchanged": ["FAIL_CLASSES", "classify()", "BASELINE_TOKENS", "BASELINE_COUNT", "白名单逻辑"]
  },
  "new_files": [
    {"rel": "SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json", "spec": "sw-rename-truth-source/v1", "rows": 218, "rows_renamed": 186},
    {"rel": "SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md", "kind": "truth_page"}
  ],
  "freeze_rebuild": {"before": 74, "after": 213, "self_reported": 213, "src_block": 213, "missing": 0, "stale": 0, "set_equal": true, "diff_list": "logs/iss438/freeze_diff_139.txt", "note": "条数由 --freeze-registry 现跑算出 (L-38) · 不写死"},
  "five_tokens": ["CHG_GND_STAR", "J_DEBUG", "L_CHG", "R_SER_SPI_CSn", "SW_KEY_CAM"],
  "five_tokens_route": "A (重建冻结表 · 不豁免 · 不改 FAIL_CLASSES · 不改 classify() 优先级)",
  "five_tokens_after": {"P1_fallthrough": 0, "P2_fallthrough": 0, "reverse_cases": "RC-8..RC-12 · 12/12 通过"},
  "new_gate_rc_attribution": {
    "rel": "SW/tools/check_sw_rename_detect_repair.py",
    "md5": "62d7043717931fea60cf04a21475b1f2",
    "bare_rc": {"before": 1, "after": 1, "red_set_before": ["T1","T2","T3","T4","T5"], "red_set_after": ["T1","T6"]},
    "selftest_rc": {"before": 0, "after": 1, "before_reading": "7/7", "after_reading": "3/7"},
    "failing_cases": ["RT-a", "RT-b", "RT-e", "RT-g"],
    "common_root_cause": "这 4 条各自把【修复前的现状形状】写成了判据常量 ⇒ 不是闸坏了 · 也不是已修好 ⇒ 需 main 重锚",
    "modified_by_this_ticket": false,
    "suggested_fix": "§4-3 的 ①~⑥ (本单未动手)"
  },
  "structural_conflicts": [
    {"id": "T1-⑤ vs T3", "proof": "表 213 ⇒ 效应量 0 (T1⑤ 红) ; 表 74 ⇒ 效应量 123 (T1⑤ 绿但 T3 红)", "needs": "main 拍 T1⑤ 的测量口径"},
    {"id": "T6 vs §3 授权", "proof": "T6 钉开工前 md5; 授权改动后必红", "needs": "main 重锚 (ISS-411 §Q4: 重锚 = main 的动作)"}
  ],
  "zero_write_board": {"md5": "611b869e13518c3c023fb178f91a0075", "size": 4940213, "mtime": "2026-11-06 07:07:17.362193413"},
  "zero_drop_tables": {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8"
  },
  "zero_hang": {"check_sw_rename_detect_repair": 0, "check_sw_rename_detect_coverage": 0},
  "zero_external": {"outbox_changed": 0, "source_gate_forbidden_imports": 0},
  "decision_taken_here": "not_decided_here",
  "open_items_to_main": 5,
  "needs_to_main": 2,
  "evidence_grade": {"measured": "本机实跑", "official": "源码/规格实读", "inferred": "由实测算出", "zero_data": "无"}
}
```
