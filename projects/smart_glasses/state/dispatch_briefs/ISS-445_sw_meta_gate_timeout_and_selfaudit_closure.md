# ISS-445 · sw-lead · 「板那一趟」SW 侧【两道元闸自己跑不完 + 自审盲区 27 道 + 账实漂移】清账 + 一道「可跑性预算」机器闸

★**本单性质**: ★★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发** ★★
★★**⇒ 合「板只改一次」纪律 ① (先派纯分析/作业包类, 不动板) ⇒ 本单绝对不许碰板 / 不许碰网表真源** ★★

---

## ★0 · 本单为什么开 (★本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)

★**① 队列现状**: ★`state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** ⇒ ★**没有一条 `open` 的内部活可派** ★ (★台账 16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外★) ★
★★**② 槽位**: ★ISS-441 (sw-lead) 已交卷 ⇒ ★**本 job 独立复核签收 (fixing → verified) ⇒ sw-lead 槽位释放** ★ · hw-lead 槽位 = ISS-443 (★真在飞 ⇒ 本单不碰★) · mech-lead 槽位 = ISS-444 (★真在飞 ⇒ 本单不碰★) ★
★★★**③ 本单的事实基础 (★全部本 job 本机实跑, ★零抄任何 agent 报告★)★★★ ★
★**★本 job 实跑 `SW/tools/check_sw_gate_chain_coverage.py` ⇒ rc=1 · wall=489s · 判据结果 5/7 通过 ★**
★★**★本 job 实跑 `SW/tools/check_sw_gate_health.py` ⇒ rc=1 · wall=283s · 闸结果 2/6 通过 ★** ★
★★**★★⇒ ★★【这两道就是 SW 域自己的【体检闸】/【自审闸】—— ★★它们自己今天就是红的, 而且自己跑不完★★】★★★ ★★

---

## ★1 · 本 job 实跑出来的七条硬事实 (★逐条可复现★)

### ★1-1 · 两道元闸今天都红 (★本 job 实跑 rc★)

| 闸 | rc | wall | 通过率 | 红项 (★本 job 实读逐字★) |
|---|---|---|---|---|
| ★`SW/tools/check_sw_gate_chain_coverage.py` ★ | **1** | **489s** | **5/7** | ★**C1** (★盘上 9 道新闸真相页机器块没登记★) + ★**C4** (★元闸盲区数漂了: 账上 18 实测 27★) ★ |
| ★`SW/tools/check_sw_gate_health.py` ★ | **1** | **283s** | **2/6** | ★**H0** (★`check_sw_board_md5_rebase_readiness.py` --selftest rc=1 + `check_sw_ref_reachability_v2.py` 末行不含自己声明的成功标志★) + ★**H1** (★`check_debug_pin_order_contract.py` 两深度 rc 不同 ⇒ 判据与环境耦合★) + ★**H2** (★2 道闸硬钉板 md5 没进 §2 的账★) + ★**H3** (★12 处板 md5 页面引用行漏登记★) ★ |

### ★1-2 · ★★【两道元闸自己跑不完 ⇒ 【体检闸体检不出自己】】★★ (★★本单最核心的一条★★)

★**本 job 本机实算 (★逐条可复现★)**:

```bash
# ① 单深度全量 selftest 耗时 (★本 job 实跑 40 道, 逐道计时★)
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
for f in $(find SW -name 'check_*.py' ! -name '*bak*' | sort); do
  s=$(date +%s%N); timeout 120 python3 "$f" --selftest > /dev/null 2>&1; e=$(date +%s%N)
  echo "$(( (e-s)/1000000 ))ms $f"
done
# ★⇒ 本 job 实跑结果: 40 道单深度 selftest 总耗时 = 282108 ms = 282 s ★

# ② chain_coverage 要跑【两个深度】⇒ 理论下界
# ★⇒ 282 s × 2 = 564 s ★★ (★本 job 实跑 wall=489 s, 与下界同量级★) ★

# ③ 关键: 门禁链给每道闸的超时是 300 s
grep -n "timeout=300" state/gate_check.py
# ★⇒ 本 job 实读: state/gate_check.py L310 `text=True, timeout=300` ⇒ ★★超 300 s 的一律判红★ ★
```

★★**⇒ ⇒ ⇒ 结论 (★本 job 本机实算, 零推★)★★**:
★**★① `check_sw_gate_chain_coverage.py` 需要 ~489~564 s, 而 `state/gate_check.py` 的闸超时是 300 s ⇒ ★★它【永远挂不进链】—— 挂进去就是超时判红★★** ★
★**★② `check_sw_gate_health.py` 需要 283 s ⇒ ★**离 300 s 只剩 17 s 余量** ⇒ ★★再加 1~2 道慢闸就超⇒ 也永远挂不进链★★** ★
★★**★③ ⇒ ★★【SW 域 40 道闸里只有 6 道在链上 (15.0%) · 链外 34 道 · 元闸 ROSTER 只扫 13 道 · 盲区 27 道】—— ★★而【唯一能发现这件事的那两道闸】自己就是红的 + 自己就跑不完★★** ★★
★★**★④ ⇒ ★★【所以 ISS-388 (元闸) + ISS-392 (覆盖率闸) 这两单, 当初的结论「SW 侧没人拦」今天依然成立, 而且【今天比 11-24 更糟】: 闸从 31 道涨到 40 道, 盲区从 18 涨到 27, 而体检闸自己 2/6 红★★** ★★

### ★1-3 · 账实漂移的具体数字 (★本 job 实读★)

| 项 | ★**账上 (ISS-392 于 11-24 记的)** ★ | ★**实测 (本 job 18:5x 实跑)** ★ | 差 |
|---|---|---|---|
| ★SW 盘上闸数 ★ | **31** | **40** | **+9** |
| ★链内闸数 ★ | 6 | 6 | 0 |
| ★链外闸数 ★ | 25 | **34** | **+9** |
| ★元闸 ROSTER 覆盖 ★ | 13 | 13 | 0 |
| ★元闸盲区 ★ | **18** | **27** | **+9** |
| ★blind_spot_classes B 类 ★ | 14 | **23** | +9 |
| ★链外闸里没登记进真相页机器块的 ★ | 0 | **9** | +9 |

★★**⇒ 那 9 道新增闸 (★本 job 实读逐条★)**: ★`check_c4_geometry_premise.py` · `check_c4_geometry_version.py` · `check_sw_mustchange_face_impact.py` · `check_sw_rename_detect_coverage.py` · `check_sw_rename_detect_repair.py` · `check_sw_silent_skip_guard.py` · `check_sw_unc45_fw_usage.py` · `check_sw_unc45_unjudgeable_closure.py` · `check_truth_page_anchor_drift.py` ★★

### ★1-4 · ★★【H3 的 12 处漏登记里, 有 3 处是 ISS-441 刚造的】★★ (★本 job 实读★)

★**ISS-441 (你上一单) 新建的真相页 `SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md` 在 §1 账里没登记 ⇒ H3 红**:
★★| 行号 | 读数 |★★
★★| `SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md:35` | 命中 1 处 |★★
★★| `SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md:45` | 命中 1 处 |★★
★★| `SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md:355` | 命中 1 处 |★★
★★⇒ ★★**另 9 处**: `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md:51/223/236/341` · `SW/BOARD_ONEPASS_C4_GEOMETRY_VERSION_MECHANISM.md:332` · `SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md:24/54/311/389/484` ★★

### ★1-5 · ★★【H2 的 2 道闸硬钉板 md5 但没进 §2 的账】★★

★`SW/tools/check_c4_geometry_premise.py` · `SW/tools/check_truth_page_anchor_drift.py` ⇒ ★★**注意: 第二道就是你自己上一单新建的闸** ⇒ ⇒ ★**【板 md5 硬钉的闸必须登记进 §2 账】这条自守规则, 你的新闸自己触发了它** ⇒ ★**这正是「元闸抓到了真问题」的例子 —— 不是元闸坏了,是真有一条该登记的没登记** ★★

### ★1-6 · 本 job 实读: 两道元闸的**零挂链**自证

```bash
grep -c "check_sw_gate_chain_coverage" state/gate_check.py   # ⇒ 0
grep -c "check_sw_gate_health"        state/gate_check.py   # ⇒ 0
```
★★**⇒ 两道元闸都是零挂链 ⇒ 它们自己的红没人看得见 ⇒ ★★这正是 ISS-388 当初要治的病, 今天【元闸自己也在病里】★★** ★★

### ★1-7 · 本 job 实读: 磁盘上 SW 域闸数是 40, 但 `state/.lastgood/` 里有大量备份板 —— ★**不属本单范围, 别去动**★

★`state/.lastgood/` 里躺着 50+ 块历史板 (★`baseline_v76mg0_chain` / `best_v76mg1_clrfix` / `board_v76*_arm_*` 等★) ⇒ ★**本单不碰它们一根手指** (★板三证守卫: 官方板 md5 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime `2026-11-06 07:07:17.362193413` 必须逐字不变★) ★

---

## ★2 · 本单要交什么 (★五件交付物★)

### ★2 · 本单要交什么 (★交卷物 五件 ★)

| 件 | 路径 | 内容 |
|---|---|---|
| ★**真相页** ★ | ★新建★ `SW/BOARD_ONEPASS_SW_META_GATE_BUDGET.md` | ★§0 依据 + §1 七条事实 (每条带复现命令 + 逐字输出 + 证据等级) + §2 【核心】元闸可跑性预算三档口径 + §2-1 机制修法建议 (交 main) + §3 9 道新闸逐条登记建议 + §4 盲区 27 道逐条 + §5 H0~H3 四条红逐条归因 + §6 本单新闸判据表 + §7 未决项 + §8 自证★ |
| ★**新机器闸** ★ | ★新建★ `SW/tools/check_sw_meta_gate_budget.py` | ★**只读** · 支持 `--selftest` (★末行必须逐字 `ALL TESTS PASS`★) · 裸跑 rc 口径自己说清 (★红的是现状还是闸坏了, 逐条写明★)★ |
| ★**交卷页** ★ | ★新建★ `HANDOFF/2026-11-30_sw-lead_ISS445_元闸可跑性预算与自审盲区清账.md` | ★B0~B6 七块 (★B0 交付清单 · B1 结论 · B2 验收自评 + 机器读数 · B3 证据分级 · B4 interface_claims · B5 未决项 · B6 自证命令 + 逐字输出★)★ |
| ★**自有分片** ★ | ★新建登记★ `state/fragments/sw.yaml` (★走 `state/frag_write.py`★) | ★artifacts ≥3 · interface_claims ≥4 · needs_from ≥2 (★`to=main` + `waiting_on=agent`★) · open_questions ≥1★ |
| ★**留证** ★ | ★新建★ `logs/iss445/` | ★≥15 件: 每条命令的逐字 stdout/stderr + rc · selftest 逐字输出 · 裸跑逐字输出 · 板三证跑前跑后对拍 · 三表 md5 对拍 · 零挂链 grep 自证 · 沙盒反向用例记录★ |

### ★2-1 · 真相页内容规格 (★新建 `SW/BOARD_ONEPASS_SW_META_GATE_BUDGET.md`★)

★**§0** 本单性质 + 纪律边界 ★
★**§1** 上面的七条事实 (★每条带 §1-N 的复现命令 + 逐字输出 + 证据等级★)
★★**§2 【核心】元闸「可跑性预算」的口径定义 (★你这一单最重要的产出★)★★:
★**每道闸要跑多久是【可测的量】⇒ 必须有【预算】⇒ 预算超了就是【闸不可用】⇒ 不可用的闸不许进链, 且【必须被登记】** ★
★★**§2-1 给出【三档预算口径】**: ★**① 单道闸 selftest 预算 (★建议 ≤ 30 s, ★理由: 门禁链闸超时 300 s, 链上有 18 道闸 ⇒ 单闸预算必须远小于 300/N★) · ② 单道元闸扫全量预算 (★本 job 实算: 40 道 × 282 s ⇒ 必须给出【能不能挂链】的判定式★) · ③ 【最关键】元闸自身预算 (★元闸是【扫全量的】闸 ⇒ 它的预算 = N × 单闸预算 ⇒ N 涨到 40 就已经超了 ⇒ ⇒ 【元闸必须在【增长的仓】里保持可跑】⇒ 这是一条【必须被机器判】的不变量★** ★
★★**§2-2 给出【机制修法】(★只许建议, 不许动手 — 见 §3 硬边界★)**: ★**① 元闸【不许扫全量】⇒ 改成【只扫链上闸 + 只扫 ROSTER 里的】⇒ 成本从 O(N) 降到 O(链上数)★ · ② 元闸【分片跑】⇒ 按目录/按前缀分组, 每组一个元闸 ⇒ 成本 O(N/k)★ · ③ 元闸【降深度】⇒ 两深度对照是 ISS-392 的核心判据 (★环境无关性★) ⇒ 若【只保留一层】⇒ 成本减半 ⇒ 【但会丢掉环境耦合检测 ⇒ 那是 H1 的判据 ⇒ ⇒ 必须一起裁, 不许只砍一半】★** ★
★★**§2-3 给出【判据方向建议】(★交 main 拍, 不许自拍★)**: ★**「一道闸能不能进链」应该由【它的实测耗时 vs 预算】决定, 而不是由【人记不记得挂】决定** ⇒ ⇒ 建议新闸把这条做成机器可判 ★**
★**§3** 9 道新闸逐条登记建议 (★每道: 名字 / 建它的单号 / 为什么该进账 / 建议进链还是登记为链外★)
★**§4** 盲区 27 道逐条列 (★本 job 实读 ROSTER 13 道 + 盘上 40 道 ⇒ 差集 27 道逐条名字★)
★**§5** H0/H1/H2/H3 四条红的逐条归因 (★每条给现读证据 + 建议改法 + 改完怎么验★)
★**§6** 本单新闸的判据表 (★T1~T5, 每条 fail-closed + 每条有反向用例★)
★**§7** 未决项 (★一件不代拍★)
★**§8** 证据分级总表 + 零写板/零落表/零挂链/零外发自证

### ★2-2 · 新机器闸内容规格 (★新建 `SW/tools/check_sw_meta_gate_budget.py`★)

★★**本闸要判的 (★每条都要有反向用例★)★★:

| # | 判据 | 判红条件 (★本 job 实读现状★) |
|---|---|---|
| ★**T1** ★ | ★**元闸可跑性预算** ★ | ★**凡是【要扫全量】的元闸, 其【实测耗时下界】= (盘上闸数) × (单闸 selftest 预算) ⇒ 超过【链上闸超时 300 s】⇒ 判红** ★★⇒ 本 job 实跑: 40 道 ⇒ 必然超 ⇒ ★**本闸今天裸跑 rc=1 = 红的是现状 (现状确实超预算), 不是闸坏了** ★★ |
| ★**T2** ★ | ★**账实漂移** ★ | ★**盘上 SW 闸数 / 链内闸数 / 元闸 ROSTER 覆盖数 / 盲区数 ⇒ 必须与真相页机器块登记值逐项一致 ⇒ 差一个就判红** ★★⇒ 本 job 实跑: 盘上 40 vs 账上 31 ⇒ 差 9 ⇒ 判红 ★★ |
| ★**T3** ★ | ★**板 md5 硬钉的闸必须登记** ★ | ★**凡是在源码里硬钉板 md5 32 位字面量的 SW 闸, 必须出现在 ISS-372 §2 的账里 ⇒ 缺一条就判红** ★★⇒ 本 job 实跑: `check_c4_geometry_premise.py` + `check_truth_page_anchor_drift.py` 缺 ⇒ 判红 ★★ |
| ★**T4** ★ | ★**板 md5 页面引用行必须登记** ★ | ★**凡是在 SW 页面里引用板 md5 的行, 必须出现在 §1 的账里 ⇒ 缺一条就判红** ★★⇒ 本 job 实跑: 12 处缺 (含 ISS-441 那 3 处) ⇒ 判红 ★★ |
| ★**T5** ★ | ★**fail-closed + 零写板 + 零挂链 + 零落表自证** ★ | ★**扫不到任何 SW 闸 ⇒ 判红 (不许因为「没扫到东西」判绿)** · ★**板三证 + 网表/脚表/BOM 三 md5 逐字未变** · ★**本闸自己在 `state/gate_check.py` 里出现 0 次 (零挂链)** ★ |

★★**验收标准 (★逐条★)★★:
★★① `--selftest` **rc=0** ⇒ 末行逐字 `ALL TESTS PASS` ⇒ ★**≥6 条反向用例, 每条都真能把它打红**★ ★★
★★② 裸跑 **rc=1** ⇒ ★**红的是现状, 不是闸坏了** ★ ⇒ ★**rc=1 时必须逐条点名它红在哪一格 (不许只说「有漂移」)** ★★
★★③ 真相页 §1 的每个数字都必须能用 §1-N 的命令复现出**逐字一致** ★★
★★④ **零改既有闸判据** ⇒ ★**不许改 `SW/tools/check_sw_gate_chain_coverage.py` / `check_sw_gate_health.py` / `check_sw_unc45_fw_usage.py` / `check_sw_unc45_unjudgeable_closure.py` / `check_truth_page_anchor_drift.py` 一个字节** ⇒ ★**它们今天的红是【现状】, 归 main 裁; 你只负责【把账摆平 + 给出改法建议】** ★★
★★⑤ **零写板 / 零落表 / 零挂链 / 零外发 / 不代拍 / 不自签** ★★

### ★2-3 · 交卷页内容规格 (★新建 `HANDOFF/2026-11-30_sw-lead_ISS445_元闸可跑性预算与自审盲区清账.md`★)

★**B0 交付清单 · B1 结论摘要 · B2 验收标准自评 + 机器读数 · B3 证据分级 · B4 接口取值声明 · B5 需求与未决项 · B6 自证复现命令 + 纪律自评** ★
★★**B0~B6 块齐全 ⇒ `state/gate_check.py` 的 Q1 必须仍是 18/18** ★★

### ★2-4 · 自有分片登记规格 (★走 `state/frag_write.py` 写 `state/fragments/sw.yaml`★)

★**artifacts ≥3 · interface_claims ≥4 · needs_from ≥2 (★`to=main` + `waiting_on=agent`★) · open_questions ≥1** ★
★★**`needs_from` 至少要交出这 3 条 (★本 job 实读: 这 3 条都是 main 的地界, 你只登记不代拍★)★★:
★★① ★**元闸可跑性预算的【三档口径】要不要就按你 §2-1 的建议定** (★连带: 元闸是【降深度】还是【分片】还是【只扫链上】★) ★
★★② ★**T2 的账实漂移 (盘上 40 vs 账上 31) 归零方式**: ★**是【重生成真相页机器块】还是【把账当现状接受】** ★
★★③ ★**那 9 道新闸逐条: 进链还是登记为链外** (★进链 = main 挂, 登记为链外 = 落 §1/§2 的账★) ★★

### ★2-5 · 留证规格 (★新建 `logs/iss445/`★)

★**≥15 件: 每条命令的逐字 stdout/stderr + rc · `--selftest` 逐字输出 · 裸跑逐字输出 · 板三证跑前跑后对拍 · 三表 md5 对拍 · 零挂链 grep 自证 · 沙盒反向用例记录** ★

---

## ★3 · 硬边界 (★违反即本单作废★)

★**① 零写板** ⇒ ★**板三证必须逐字不变**: md5 `611b869e13518c3c023fb178f91a0075` / size `4,940,213` / mtime `2026-11-06 07:07:17.362193413` ⇒ ★**不许跑任何布线臂 / 不许跑任何生成器 / 不许碰 `state/.lastgood/` 里的任何板** ★
★**② 零落表** ⇒ ★**`HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` 三 md5 逐字不变** ⇒ ★**不许改网表真源 / 不许改脚表 / 不许改 BOM** ★
★**③ 零改既有闸判据** ⇒ ★**不许改 `SW/tools/check_sw_gate_chain_coverage.py` / `check_sw_gate_health.py` / `check_sw_unc45_fw_usage.py` / `check_sw_unc45_unjudgeable_closure.py` / `check_truth_page_anchor_drift.py` / `check_c4_geometry_premise.py` / `check_c4_geometry_version.py` / `check_sw_rename_detect_repair.py` / `check_sw_rename_detect_coverage.py` / `check_sw_silent_skip_guard.py` 一个字节** ⇒ ★★**它们今天的红是【现状】, 归 main 裁; 你只负责【把账摆平 + 给出改法建议】★★** ★
★**④ 零改已签收页正文** ⇒ ★**不许改 `SW/BOARD_ONEPASS_SW_GATE_CHAIN_COVERAGE.md` / `SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md` / `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` / `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` 的机器块或正文一个字节** ⇒ ★**你只许【新建自己的页】+ 【给 main 建议】** ★
★**⑤ 零挂链** ⇒ ★**新闸不许自己进 `state/gate_check.py`** ⇒ ★**挂不挂是 main 的地界** ⇒ ★**自证: `grep -c "check_sw_meta_gate_budget" state/gate_check.py` 必须 = 0** ★
★**⑥ 零代拍** ⇒ ★**不许改任何真相页的判据方向 / 不许代 main 决定【那 9 道闸进不进链】/ 不许代 main 定【元闸预算口径】** ★
★**⑦ 零外发** ⇒ ★**不许发任何邮件 / 询价 / 问询 / 采购 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案** ★
★**⑧ 零自签** ⇒ ★**不许改 `state/issue_log.yaml`** ★
★**⑨ 只写自己那一份分片** ⇒ ★**不许写 `state/fragments/{hw,mech,pm}.yaml`** ★
★**⑩ 沙盒只写项目盘** ⇒ ★**不许往系统 `/tmp` 写 (★本机 `/tmp` 带 usrquota 且配额已满 ⇒ 不指会 EDQUOT 假红★) ⇒ ★**沙盒一律 `tmp/iss445/`** ★
★**⑪ 零改别人的分片 + 零改既有脚本** ⇒ ★**只许新建 `SW/tools/check_sw_meta_gate_budget.py` + `SW/BOARD_ONEPASS_SW_META_GATE_BUDGET.md` + `HANDOFF/2026-11-30_sw-lead_ISS445_*.md` + `logs/iss445/` + 自己分片** ★
★**⑫ 每做完一件交付物立刻落盘 (★别攒到最后★)** ⇒ ★**交卷页 + 自有分片优先 (这两个才是 main 签收的凭据)★** ★**时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页的「未完成」段, 不许交半份然后什么都不留** ★

---

## ★4 · 交卷前必跑 (★逐字贴进交卷页★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 新闸自测 (★rc 必须 0 · 末行必须 ALL TESTS PASS★)
python3 SW/tools/check_sw_meta_gate_budget.py --selftest

# ② 新闸裸跑 (★rc=1 = 红的是现状·逐条点名★)
python3 SW/tools/check_sw_meta_gate_budget.py

# ③ 真相页 §1 的每个数字复现 (★逐条命令 + 逐字输出★)
python3 SW/tools/check_sw_gate_chain_coverage.py
python3 SW/tools/check_sw_gate_health.py

# ④ 合并 + 门禁 (★rc 必须 0 · Q1 必须 18/18★)
python3 state/merge.py
python3 state/gate_check.py

# ⑤ 板三证 + 三表 md5 (★跑前跑后逐字相同★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv

# ⑥ 零挂链自证 (★必须全 0★)
grep -c "check_sw_meta_gate_budget" state/gate_check.py
```

★★**★交卷页里必须贴上 ★每条命令的逐字输出★ ⇒ 不许只写「已验证」★★** ★

---

## ★5 · 额外纪律 (★派活书统一抬头 + 本单特化★)

★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`)** ★
★**② 只写本任务允许的文件, 不碰别人的** ★
★**③ 证据分级 `[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 必须标** ★
★★**④ ★★不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项★★** ★
★**⑤ 主控纪律 (★板只改一次★)**: ★**本单是【纯查证/纯分析/新建真相页+新建闸】类 ⇒ 零写板 ⇒ 合纪律 ①** ★ ⇒ ★**真动板那一趟必须一次做完 (位号改名 + 板侧同步 B-1~B8 + 布局修正 + 布线 45→0 + Gerber/投产包重出 同一趟做完) ⇒ 本单不许碰其中任何一项** ★
★★**⑥ ★★本单【不许】把 §2-3 的三条 needs_from 当成"我建议这么办所以就办了" ⇒ ★★那是 main 的地界★ ★★** ★
★★**⑦ ★★本单【不许】用「先把它挂进链就能看见」当答案 ⇒ ★★挂链是 main 的地界, 而且本 job 实读已证明【挂进去只会超时判红】(★489 s vs 300 s★) ⇒ ★★正确答案是【改元闸的成本结构】, 不是【硬挂】★★** ★
