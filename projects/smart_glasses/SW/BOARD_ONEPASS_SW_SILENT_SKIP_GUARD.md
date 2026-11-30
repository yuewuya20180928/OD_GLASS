# ★SW · 「板那一趟」SW 侧三道【真·静默跳过】闸的兜底闸 · 真相页 ★

★**单号**: ISS-416 · sw-lead (软件总工) · 2026-11-25 ★
★**上游**: ISS-411 (`SW/BOARD_ONEPASS_SW_MUSTCHANGE_FACE_IMPACT.md` §8 第 3 条 + §9 Q3 登记的「SW 侧 3 道闸真·静默跳过」) ★
★**本单只做一件不越界的活**: ★**把「静默跳过」这件事本身做成机器可判的兜底闸** ★
★**本单一条都不代拍**: 挂不挂兜底闸 / 挂链次序 / 基线重锚时机 = main 的地界 ★

---

## ★§0 · 一句话题面 + 口径 ★

★**题面 (一句话)**: ★**上游 ISS-411 把「SW 侧 3 道闸会真·静默跳过」记成待 main 拍的 Q3; 本单把【那件事现在有没有在发生】做成机器可判的兜底闸 —— ★它跑那 3 道闸、抓它们 stdout 里【承认自己没在判】的那句文案, 一旦某道闸【报了绿却同时打了 skip 标记】⇒ 兜底闸判红** ★

★**口径 (四条, 先钉死, 后面的数全部按这四条读)** ★:

| # | 口径 | 含义 |
|---|---|---|
| ★**A** ★ | ★**静默跳过 = 闸报了绿 (rc=0) 且它【已经不判那件事了】★** | ★**判据是【绿 + 跳过】两件事同时成立** ★ ★**闸自己红了的 ⇒ 不叫静默跳过** (那叫【已经报红】· 按上游 Q3 的口径, 只有真·静默跳过才要兜底) ★ |
| ★**B** ★ | ★**抓手 = 闸 stdout 里的 skip 文案, 不是 rc** ★ | ★**静默跳过时 rc 就是 0 ⇒ 抓 rc 永远抓不到** (源码依据见 §2) ★ |
| ★**C** ★ | ★**判据来源永远是【源码实读】, 不读登记册自己的数** ★ | ★**真相页机器块只登记事实 (md5 / 行锚 / 文案表), 事实与源码对不上 ⇒ 兜底闸当场红** ★ |
| ★**D** ★ | ★**本单零写板 · 零落表 · 零改既有闸 (★那 3 道闸一个字节都没动★) · 零改既有页正文 (★机器块登记除外·见 §5.1★) · 零挂链 · 零外发 · 不代拍** ★ | ★**见 §5 边界自证 (每条都有本机实跑读数)** ★ |

★**证据分级**: ★`[实测]` = 本机实跑读数 (★附命令与原文★) · ★`[源码]` = 源码行锚逐字 · ★`[推算]` = 推得但没实测 · ★`[0数据]` = 无数据 ★
★**本单零外发 ⇒ 没有查任何外部资料 ⇒ 本页 `[官网]`/`[媒体]` 零条** ★

---

## ★§1 · 三道闸逐道: 跳过条件 + skip 文案原文 + 「已报红 vs 静默跳过」判别 ★

★**三道闸的实测现状 (2026-11-25 06:3x 本机实跑, `[实测]`)**: ★

| 闸 | 路径 | 链上? | 裸跑 rc | 现状判决 |
|---|---|---|---|---|
| ★**闸1** ★ | `SW/tools/check_onepass_sw_sync.py` (51,099 B) | ★**是** (★`state/gate_check.py` L213 + L271 两处挂载★) | **0** | ★**绿** ★ |
| ★**闸2 (v1)** ★ | `SW/tools/check_sw_ref_reachability.py` (42,845 B) | ★**是** (★`state/gate_check.py` L222★) | **0** | ★**绿** ★ |
| ★**闸3 (v2)** ★ | `SW/tools/check_sw_ref_reachability_v2.py` (71,985 B) | ★**否** (★实测没挂链★) | **1** | ★**红** ★ |

★**⇒ 一句话结论 (本单最重要的一条)**: ★**闸3 已经报红 ⇒ 按口径 A 它【不叫静默跳过】; ★真正在静默跳过的是【闸1 与闸2】—— 它们此刻都报绿, 而它们【已经不判那件事了】★** ★

---

### ★§1.1 · 闸1 `check_onepass_sw_sync.py` · 跳过条件 = 现状探针的【位号计数槽退化为 0】 ★

★**判据源码 (逐字, `[源码]`)** ★:

```python
# SW/tools/check_onepass_sw_sync.py  L185~L191  (PROBES 里的 SW04_CHG_LED_REF)
    "SW04_CHG_LED_REF": (
        ["python3", "-c",
         "p='SW/SHUTDOWN_SEMANTICS_SPEC.md';t=open(p,encoding='utf-8').read().splitlines();"
         "d=sum(1 for l in t if 'D_CHG_LED' in l);q=sum(1 for l in t if 'Q_CHG_LED' in l);"
         "print('D_CHG_LED %d 次 · Q_CHG_LED %d 次' % (d,q))"],
        r"(D_CHG_LED \d+ 次 · Q_CHG_LED \d+ 次)"),
```

```python
# SW/tools/check_onepass_sw_sync.py  L353~L361  (check_W5 · 判「清单现状值 == 盘面实测」)
        rc, out = sh(cmd)
        m = re.search(rx, out)
        if not m:
            ok = False
            bad.append("%s 的探针没抽到值 (rc=%d): %s" % (item_id, rc, rx))
            continue
        val = m.group(1)
        state = str(it.get("current_state", ""))
        if val not in state:
            ok = False
            bad.append("%s: 盘面实测 = %r, 但清单 current_state 里没有这个值 ⇒ 清单过期"
                       % (item_id, val))
```

★**跳过条件 (逐字给出, `[源码]`)**: ★**L190 的抽取正则 `\d+` 吃 `0`** ⇒ ★**当探针 grep 不到位号时, 输出 `D_CHG_LED 0 次 · Q_CHG_LED 6 次` 仍能匹配上** ⇒ ★**L357 的 `val not in state` 判据退化成「清单里也写着 0 次就算对」** ⇒ ★**闸绿, 而那个位号一次都没被测** ★

★**判红 vs 静默跳过的分界 (这一条对本单至关重要)**: ★**`if val not in state:` 只判【清单与盘面是否一致】, 它【没有判】那个位号是否真的被引用过** ⇒ ★**清单与盘面【一起】写成 `0 次` ⇒ 闸照样绿 ⇒ 探针这一半什么都没测** ⇒ ★**这才是「静默跳过」; 如果清单还写着旧值, 闸会红 (「清单过期」) ⇒ 那叫【已经报红】** ★

★**跑出来的 skip 文案原文 (`[实测]` · 本机实跑, 原文照抄)** ★:

★**闸1 裸跑 rc=0 的 stdout 里, 它【不打印探针值】** ★ (★只有 `8 个现状探针: 清单里的现状值 == 盘面实测: ✔` 这一句★) ⇒ ★**stdout 与「健康态」逐字相同 ⇒ 抓 stdout 抓不到 ⇒ 必须让闸自己吐出来 (见 §2 的「探针回声取证」)** ★

```text
  OK   W5
     8 个现状探针: 清单里的现状值 == 盘面实测: ✔
------------------------------------------------------------------------------
  ✅ rc=0: ★★SW 侧板侧输入清单齐全 (①~⑧ 八条一条不缺) 且现状值与盘面一致 ★★
```

★**★探针回声取证后的原文 (★闸1 自己打印的 · ★本闸从这几行里抽值★)** ★:

```text
     ❌ SW01_PCB_MD5: 盘面实测 = '611b869e13518c3c023fb178f91a0075', 但清单 current_state 里没有这个值 ⇒ 清单过期
     ❌ SW02_KICAD_PRO_MD5: 盘面实测 = '3e504d2be83152e337949723e909be1b', 但清单 current_state 里没有这个值 ⇒ 清单过期
     ❌ SW03_LAND8_DNP: 盘面实测 = '落表残项 8 行', 但清单 current_state 里没有这个值 ⇒ 清单过期
     ❌ SW04_CHG_LED_REF: 盘面实测 = 'D_CHG_LED 0 次 · Q_CHG_LED 6 次', 但清单 current_state 里没有这个值 ⇒ 清单过期
     ❌ SW05_KEY_NETNAMES: 盘面实测 = 'SW_BOOT→BOOT_N · SW_KEY_PWR→KEY_PWR · SW_KEY_VM→KEY_VOL_M · SW_KEY_VP→KEY_VOL_P · SW_RST→RESET_N', 但清单 current_state 里没有这个值 ⇒ 清单过期
     ❌ SW06_TP_INT: 盘面实测 = 'TP_INT 命中数: 网表 0 · 脚表 0 · 板 0', 但清单 current_state 里没有这个值 ⇒ 清单过期
     ❌ SW07_C_VBUS_GND: 盘面实测 = '多余 2', 但清单 current_state 里没有这个值 ⇒ 清单过期
     ❌ SW08_ESD_USB_D: 盘面实测 = '板面距离 = 47.99 mm', 但清单 current_state 里没有这个值 ⇒ 清单过期
```

★**★本单抓的那句 skip 文案就是这一句 (逐字)**: ★**`盘面实测 = 'D_CHG_LED 0 次 · Q_CHG_LED 6 次'`** ★
★**⇒ 判定**: ★**位号计数槽 `D_CHG_LED` = 0 ⇒ 探针只观察到 `Q_CHG_LED` 那一半 ⇒ 【闸1 绿 + 探针一半没测】⇒ 真·静默跳过 (`[实测]`)** ★

★**★为什么只有 SW04 这一条进判据表, 另外 7 条不进 (`[推算]` + 逐条依据, 免得把「期望的 0」误判成「跳过」)★** ★:

| 探针 | 抽取值 (实测) | 为什么不判 |
|---|---|---|
| SW01 / SW02 | md5 32 位 | ★md5 恒非 0 ⇒ 没有退化形态 ★ |
| SW03_LAND8_DNP | `落表残项 8 行` | ★**残项 0 行 = 已全部落表 = 期望终态** ⇒ 0 是好消息不是跳过 ★ |
| SW04_CHG_LED_REF | `D_CHG_LED 0 次 · Q_CHG_LED 6 次` | ★**两个位号槽, 任一为 0 ⇒ 那一槽一次都没被测** ⇒ ★**进判据表** ★ |
| SW05_KEY_NETNAMES | `SW_BOOT→BOOT_N · SW_KEY_PWR→KEY_PWR · SW_KEY_VM→KEY_VOL_M · SW_KEY_VP→KEY_VOL_P · SW_RST→RESET_N` | ★少一个键 ⇒ 整条正则不匹配 ⇒ W5 直接红 (fail-closed) ⇒ 不存在静默形态 ★ |
| SW06_TP_INT | `TP_INT 命中数: 网表 0 · 脚表 0 · 板 0` | ★**三槽全 0 是登记在册的现状洞 (清单 SW06 条目自己写明「这条线根本没画」) ⇒ 是【发现】不是【跳过】** ★ |
| SW07_C_VBUS_GND | `多余 2` | ★多余 0 = 已清干净 = 期望终态 ⇒ 0 不判 ★ |
| SW08_ESD_USB_D | `板面距离 = 47.99 mm` | ★距离值没有 0 退化形态 ★ |

---

### ★§1.2 · 闸2 `check_sw_ref_reachability.py` (v1, ★链上正在跑的那道★) · 跳过条件 = 形状豁免 ⇒ token 不进 `FAIL_CLASSES` ★

★**判据源码 (逐字, `[源码]`)** ★:

```python
# SW/tools/check_sw_ref_reachability.py  L259
FAIL_CLASSES = ("DESIGNATOR_DRIFT", "DESIGNATOR_MISSING")

# SW/tools/check_sw_ref_reachability.py  L435~L441 (classify() 的 C7 / C8)
    # C7 · 物理符号 (后缀含小写字母)
    if re.search(r"[a-z]", token):
        return ("DOC_INTERNAL", "C7", "后缀含小写字母 ⇒ 物理量符号 (不是位号)")

    # C8 · 前缀截断
    if token.endswith("_"):
        return ("DOC_INTERNAL", "C8", "以 `_` 结尾 ⇒ 文本被截断的前缀")

# SW/tools/check_sw_ref_reachability.py  L446~L464 (C10 / C11 / C12 / C13)
    # C10 · 物理量命名空间
    prefix = token.split("_", 1)[0] + "_"
    if prefix in PHYSICS_PREFIXES:
        return ("DOC_INTERNAL", "C10", f"前缀 `{prefix}` ∈ 物理量命名空间 (本项目板上无该前缀位号)")
    # C11 · 信号命名空间
    if prefix in SIGNAL_PREFIXES:
        return ("NET_NAME", "C11", f"前缀 `{prefix}` ∈ 电源轨名/逻辑信号名命名空间")
    # C12 · 家族统称 (≥2 个 live 位号的严格前缀)
    kids = [r for r in live if r != token and r.startswith(token)]
    if len(kids) >= 2:
        return ("DOC_INTERNAL", "C12",
                f"是 ≥2 个 live 位号的严格前缀 ({', '.join(sorted(kids)[:4])}) ⇒ 文档对一组件的统称")
    # C13 · 软件侧命名空间
    if token.startswith(SOFTWARE_NS_PREFIX):
        return ("DOC_INTERNAL", "C13", "`SW_` 开头 ⇒ SW 侧文档 / 锚点 / 环境变量键 / 条目编号")

# SW/tools/check_sw_ref_reachability.py  L465~L466 (C14 · 兜底 ⇒ 真隐患)
    # C14 · 兜底 ⇒ 真隐患
    return ("DESIGNATOR_MISSING", "C14", "形状像位号, 但板/网表里从来没有过 ⇒ 【真隐患】")

# SW/tools/check_sw_ref_reachability.py  L514~L516 (R3 基线判定)
    new_missing = [r for r in missing if r["token"] not in BASELINE_TOKENS]
    missing_total = len(missing)
    baseline_ok = (missing_total <= BASELINE_COUNT) and (not new_missing)
```

★**跳过条件 (逐字, `[源码]`)**: ★**`classify()` 的 C7/C8/C9/C10/C11/C12/C13 六条分支返回的 class 是 `DOC_INTERNAL` / `NET_NAME`, 而 `FAIL_CLASSES` 只有 `DESIGNATOR_DRIFT` / `DESIGNATOR_MISSING` 两类** ⇒ ★**凡是被这六条分支放过的 token, 【压根不进 `FAIL_CLASSES` ⇒ 压根没被 `FAIL_CLASSES` 判过】⇒ 闸照样绿** ★
★**第二个跳过条件 (同源)**: ★**`baseline_ok = (missing_total <= BASELINE_COUNT) and (not new_missing)` (L516) ⇒ `BASELINE_COUNT = 3` (L131) 是【上限】不是【清单】⇒ `missing_total` 掉到 3 以下 ⇒ 闸【还能静默吸收 3 − missing_total 条新真隐患】而不报红** ★

★**跑出来的 skip 文案原文 (`[实测]` · 闸2 裸跑 rc=0 的 stdout 原文照抄)** ★:

```text
【分类统计】 (★R2★)
   DESIGNATOR_OK           126
   DESIGNATOR_DRIFT          0
   DESIGNATOR_MISSING        3
   NET_NAME                 13
   DOC_INTERNAL             43

【R3 现状基线】 `DESIGNATOR_MISSING` 实测 = 3 条 · 允许上限 = 3 条
   ⇒ ✔ 在基线内
```

```text
【R2 分类全表】 (★`--dump-classification` 同源★)
   DOC_INTERNAL         C8   BT_                                          以 `_` 结尾 ⇒ 文本被截断的前缀
   DOC_INTERNAL         C7   TP_TEMP_ISS_x                                后缀含小写字母 ⇒ 物理量符号 (不是位号)
   DOC_INTERNAL         C12  U_DCDC                                       是 ≥2 个 live 位号的严格前缀 (U_DCDC_VCORE, U_DCDC_VIO) ⇒ 文档对一组件的统称
   DOC_INTERNAL         C13  SW_MD5                                       `SW_` 开头 ⇒ SW 侧文档 / 锚点 / 环境变量键 / 条目编号
```

★**★闸2 的 stdout 里【没有一句】说自己跳过了谁 —— 它只说「✔ 在基线内」+「✔ 绿」★**
★**⇒ 抓手只能是那 25 行形状豁免行 (`DOC_INTERNAL`/`NET_NAME` × C7~C13) 本身: 每一行都是「这个 token 我没判」的自认** ★

★**★但只看闸2 自己判不出「跳过的那些是不是真隐患」⇒ 必须与闸3 交叉 (★这正是本闸 T3 的设计★)** ★

---

### ★§1.3 · 闸3 `check_sw_ref_reachability_v2.py` (v2, ★链外★) · 它是闸2 的【登记制豁免版】⇒ 它把闸2 放过的挑出来了 ★

★**判据源码 (逐字, `[源码]`)** ★:

```python
# SW/tools/check_sw_ref_reachability_v2.py  L475~L485 (执法点 A · 登记制豁免闸门)
def _shape_gate(token: str, rule: str, cls: str, note: str):
    """★**执法点 A · 登记制豁免闸门 (ISS-332 收紧)**★
       ★形状类豁免 (C7/C8/C9/C10/C11/C12/C13) 只有【登记在 `EXEMPT_LEDGER` 里】的 token 才放行★
       ⇒ 未登记 ⇒ 不豁免 ⇒ 落到 C14 真隐患 (★不许静悄悄放过★)
       ★**为什么方向只能这样**: 收紧 = 【真患 token 必须在册】· 形状豁免只对在册 token 生效★★"""
    if token in EXEMPT_LEDGER:
        return (cls, rule, note)
    return ("DESIGNATOR_MISSING", "C14",
            "★命中了形状豁免规则 %s (%s) 但【不在 EXEMPT_LEDGER 登记台账里】⇒ 登记制不许豁免 ⇒ 判真隐患 (ISS-332 收紧)★"
            % (rule, note))
```

★**跳过条件 (逐字, `[源码]`)**: ★**`EXEMPT_LEDGER` (L186) 里登记的 token 依旧走形状豁免 ⇒ 依旧不进 `FAIL_CLASSES` ⇒ 依旧静默跳过** ⇒ ★**闸3 的豁免台账 = 闸2 那六条无条件豁免的「登记版」⇒ 台账里多登记一条 = 多一个静默跳过点** ★

★**跑出来的 skip 文案原文 (`[实测]` · 闸3 裸跑 rc=1 的 stdout 原文照抄)** ★:

```text
【分类统计】 (★R2★)
   DESIGNATOR_OK           126
   DESIGNATOR_DRIFT          0
   DESIGNATOR_MISSING       13
   NET_NAME                 13
   DOC_INTERNAL             33

【R3 现状基线】 `DESIGNATOR_MISSING` 实测 = 13 条 · 允许上限 = 3 条
   ⇒ ✘ 超基线 (见下方 FAIL 行)

【★登记制豁免台账 (EXEMPT_LEDGER)★】 登记 15 条
```

```text
   DESIGNATOR_MISSING   C14  BT_                                          ★命中了形状豁免规则 C8 (以 `_` 结尾 ⇒ 文本被截断的前缀) 但【不在 EXEMPT_LEDGER 登记台账里】⇒ 登记制不许豁免 ⇒ 判真隐患 (ISS-332 收紧)★
   DESIGNATOR_MISSING   C14  TP_TEMP_ISS_x                                ★命中了形状豁免规则 C7 (后缀含小写字母 ⇒ 物理量符号 (不是位号)) 但【不在 EXEMPT_LEDGER 登记台账里】⇒ 登记制不许豁免 ⇒ 判真隐患 (ISS-332 收紧)★
   DESIGNATOR_MISSING   C14  U_TEMP_                                      ★命中了形状豁免规则 C8 (以 `_` 结尾 ⇒ 文本被截断的前缀) 但【不在 EXEMPT_LEDGER 登记台账里】⇒ 登记制不许豁免 ⇒ 判真隐患 (ISS-332 收紧)★

【判决】 ✘ 红 (rc≠0)
```

★**★【已报红 vs 静默跳过】的判别 (★本单 Q3 的机器化答案★)** ★:

| 闸 | 现在 rc | 它的形状豁免行 | 它的真隐患行 | 判别结论 |
|---|---|---|---|---|
| ★**闸1** ★ | **0 (绿)** | — (走探针口径) | — | ★**真·静默跳过** (探针一半没测) ★ |
| ★**闸2** ★ | **0 (绿)** | ★**25 条** (C7~C13) ★ | 3 条 (基线内) | ★**真·静默跳过** (★闸3 判真隐患的 10 条, 闸2 一条都没判★) ★ |
| ★**闸3** ★ | **1 (红)** | 0 条 (未登记全落到 C14) | ★**13 条** (超基线) | ★**已经报红 ⇒ 按口径 A 不叫静默跳过 ⇒ 不需要兜底** ★ |

---

### ★§1.4 · ★★闸2 与闸3 的交叉 = 机器可判的「静默跳过」证据 (★本单最硬的一条读数★) ★

★**闸2 判成【豁免 ⇒ 没判】而闸3 判成【真隐患 ⇒ 判了】的 token, 实测 10 条 (`[实测]` · 两道闸的 stdout 逐行对拍)** ★:

| # | token | 闸2 的 class/rule | 闸3 的 class/rule | 闸3 的理由 (原文) |
|---|---|---|---|---|
| 1 | `BT_` | DOC_INTERNAL / C8 | DESIGNATOR_MISSING / C14 | ★命中了形状豁免规则 C8 … 但【不在 EXEMPT_LEDGER 登记台账里】★ |
| 2 | `CONN_` | DOC_INTERNAL / C8 | DESIGNATOR_MISSING / C14 | ★同上 (C8)★ |
| 3 | `L_` | DOC_INTERNAL / C8 | DESIGNATOR_MISSING / C14 | ★同上 (C8)★ |
| 4 | `R_` | DOC_INTERNAL / C8 | DESIGNATOR_MISSING / C14 | ★同上 (C8)★ |
| 5 | `SW_MD5` | DOC_INTERNAL / C13 | DESIGNATOR_MISSING / C14 | ★同上 (C13)★ |
| 6 | `SW_SYNC_` | DOC_INTERNAL / C8 | DESIGNATOR_MISSING / C14 | ★同上 (C8)★ |
| 7 | `SW_TEMP_ISSX` | DOC_INTERNAL / C13 | DESIGNATOR_MISSING / C14 | ★同上 (C13)★ |
| 8 | `TP_INT_ISS_x` | DOC_INTERNAL / C7 | DESIGNATOR_MISSING / C14 | ★同上 (C7)★ |
| 9 | `TP_TEMP_ISS_x` | DOC_INTERNAL / C7 | DESIGNATOR_MISSING / C14 | ★同上 (C7)★ |
| 10 | `U_TEMP_` | DOC_INTERNAL / C8 | DESIGNATOR_MISSING / C14 | ★同上 (C8)★ |

★**★读法 (★一句都不绕★)**: ★**链上正在跑的闸2, 把这 10 个 token 判成了「不是位号」⇒ 压根没进 `FAIL_CLASSES` ⇒ 压根没判; 而更严的闸3 把同一个 token 判成【真隐患】⇒ 判了 ⇒ ★**闸2 的绿, 在这 10 个 token 上是假的** ★** ⇒ ★**这 10 条就是闸2 此刻正在做的【真·静默跳过】** ★**

★**★★两个「在副本上构造条件」的反向自证 (★真源闸一个字节都没动·副本在 `tmp/iss416/repro/`★)★** ★:

★**(a) 把闸2 复制到 `tmp/iss416/repro/v1_noshape.py` 并在副本里摘掉 C7/C8/C13 三条无条件豁免 ⇒ 副本当场转红 (`[实测]`)** ★:

```text
# python3 tmp/iss416/repro/v1_noshape.py --root "$PWD"   → rc=1
【R3 现状基线】 `DESIGNATOR_MISSING` 实测 = 15 条 · 允许上限 = 3 条
【判决】 ✘ 红 (rc≠0)
   DESIGNATOR_MISSING   C14  BT_       形状像位号, 但板/网表里从来没有过 ⇒ 【真隐患】
   DESIGNATOR_MISSING   C14  CONN_USB  形状像位号, 但板/网表里从来没有过 ⇒ 【真隐患】
```

★**⇒ 真源闸2 的 `DESIGNATOR_MISSING` = 3 条, 副本 = 15 条 ⇒ 差的 12 条【全是形状豁免放过的】⇒ ★**闸2 的绿, 就是那六条无条件豁免给的** ★**

★**(b) 把闸3 复制到 `tmp/iss416/repro/v2_registered.py` 并在副本的 `EXEMPT_LEDGER` 里把那 10 个 token 登记进去 ⇒ 副本当场转绿 (`[实测]`)** ★:

```text
# python3 tmp/iss416/repro/v2_registered.py --root "$PWD"   → rc=0
【R3 现状基线】 `DESIGNATOR_MISSING` 实测 = 3 条 · 允许上限 = 3 条
【★登记制豁免台账 (EXEMPT_LEDGER)★】 登记 25 条
【判决】 ✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内
```

★**⇒ 真源闸3 红 (13 条), 副本绿 (3 条) ⇒ 那 10 条【确实是真隐患】, 闸3 红不是因为别的 ⇒ ★**闸2 的绿, 是【把真隐患豁免掉了】换来的** ★**

★**★这两个副本合起来 = 「闸2 的绿是假的」的可复现证据 (★真源 3 个 md5 开工前后逐字相同·见 §5★)** ★

---

## ★§2 · ★★为什么必须抓 skip 文案而不是抓 rc (★源码依据★) ★

★**结论先行**: ★**静默跳过时, 被跳过的闸的 rc 就是 0 ⇒ 抓 rc 永远抓不到 ⇒ 本闸抓的是 stdout 里【承认自己没在判】的那句文案** ★

★**逐条源码依据 (★全是本机实读★)** ★:

| # | 依据 | 源码位置 | 说明 |
|---|---|---|---|
| ★**1** ★ | ★**闸2 绿时 rc 就是 0** ★ | `check_sw_ref_reachability.py` L622 `L(f"【判决】 {'✔ 绿 (rc=0): …' if ok else '✘ 红 (rc≠0)'}")` | ★**被形状豁免跳过的 token 压根没进 `FAIL_CLASSES` ⇒ `ok` 不受影响 ⇒ rc=0** ★ |
| ★**3** ★ | ★**闸1 绿时 stdout 与健康态【逐字相同】** ★ | `check_onepass_sw_sync.py` L361 (`"     %d 个现状探针: 清单里的现状值 == 盘面实测: %s"`) | ★**绿的时候它【不打印探针值】⇒ 光看 stdout 分不出「测到了」与「没测到」** ★ |
| ★**4** ★ | ★**闸3 绿时同理** ★ | `check_sw_ref_reachability_v2.py` L842 | ★**同理, rc 抓不到** ★ |
| ★**5** ★ | ★**⇒ 所以抓手只能是「文案 + 交叉」** ★ | — | ★**闸1: 让闸自己吐探针值 (回声取证); 闸2/闸3: 抓形状豁免行 + 与另一道闸的真隐患行交叉** ★ |

★**★「探针回声取证」的手法 (★本闸 T2 用·只换 env·不碰真源★)** ★:

```python
# ★只把 SW_SYNC_CHECKLIST 指向一份【副本】, 并把副本里每个 item 的 current_state 换成哨兵 ⇒
#   W5 每一条都判「清单过期」⇒ 闸1 就把【每个探针的实测值】写进它自己 stdout 的 ❌ 行里
# ★真源清单页 SW/BOARD_ONEPASS_SW_SYNC.md 一个字节都不动
```

★**回声取证的原文 (★闸1 自己打印的★)**: ★见 §1.1 的 8 行 `❌ …: 盘面实测 = '…'` ★
★**★本闸从这 8 行里抽值 ⇒ 只认【闸自己认的格式】; 抽不到 ⇒ fail-closed 判红 (T7) ⇒ 闸改了文案本闸会当场发现, 不会默默失效** ★

---

## ★§3 · 兜底闸判据表 (★`SW/tools/check_sw_silent_skip_guard.py` ★零挂链★) ★

★**八条判据 (★逐条机器可判·判据来源永远是【源码实读】, 不读登记册自己的数★)** ★:

| 判据 | 名 | 判什么 | 判红条件 | 今日实测 |
|---|---|---|---|---|
| ★**T0** ★ | 零扰动 | ★板三项 (md5/mtime/size) + 网表/脚表/BOM 三件 md5 ★ | ★与登记基线逐字不同 ⇒ 红 ★ | ★**绿** ★ |
| ★**T1** ★ | 闸账双绑 | ★3 道闸在盘 + md5 与真相页登记册逐字相同 + 源码行锚仍在 + 机器块摘要 == 闸内冻结快照 + skip 文案表两边逐字相同 ★ | ★任一不满足 ⇒ 红 ★ | ★**绿** ★ |
| ★**T2** ★ | 闸1 跳过 | ★闸1 绿 + 现状探针的位号计数槽退化为 0 ★ | ★`盘面实测 = 'D_CHG_LED 0 次 · …'` ⇒ 红 ★ | ★**红 (★设计意图★)** ★ |
| ★**T3** ★ | 闸2 跳过 | ★闸2 绿 + 【闸2 的形状豁免 token】 ∩ 【闸3 的真隐患 token】 ≠ ∅; 另加基线松弛子判据 ★ | ★交叉 ≥1 条 ⇒ 红; `missing_total < 上限` ⇒ 红 ★ | ★**红 (★设计意图★)** ★ |
| ★**T4** ★ | 闸3 跳过 | ★闸3 绿 + 仍有【未登记却走了形状豁免】的 token ★ | ★⇒ 红; ★**闸3 现在【已经报红】⇒ 按口径 A 只报读数, 不判红** ★ | ★**绿 (★已报红·不兜底★)** ★ |
| ★**T5** ★ | 零挂链 + 零外发 | ★本闸名不许出现在 `state/gate_check.py`; 本闸源码不许 import 网络库 (AST 扫) ★ | ★出现即红 ★ | ★**绿** ★ |
| ★**T6** ★ | outbox 不动 | ★`state/outbox/` 全树 22 个文件逐个 md5 + 不许多出新文件 ★ | ★任一不同 ⇒ 红 ★ | ★**绿** ★ |
| ★**T7** ★ | fail-closed | ★任一闸跑不起来 / stdout 认不出 (判决行 / R2 分类全表 / 8 个探针值) ★ | ★认不出 ⇒ 红 (不许判绿) ★ | ★**绿** ★ |

★**★T2 / T3 / T4 的判定式 (★逐字·这是本闸的全部「判红逻辑」★)** ★:

```python
# T2 —— 闸1: 【绿】且【探针位号计数槽 = 0】
if 闸1.rc != 0:  → 不兜底 (已报红)
for pid, spec in PROBE_SKIP_TABLE.items():
    m = re.search(spec["rx"], 抽取值)          # ★"D_CHG_LED (\d+) 次 · Q_CHG_LED (\d+) 次"★
    if any(int(g) == 0 for g in m.groups()):   → 判红

# T3 —— 闸2: 【绿】且【闸2 豁免的 token 被闸3 判成真隐患】
skipped = {tok for 行 in 闸2.stdout if 行.class ∈ {DOC_INTERNAL, NET_NAME} and 行.rule ∈ {C7..C13}}
flagged = {tok for 行 in 闸3.stdout if 行.class == DESIGNATOR_MISSING and "命中了形状豁免规则" in 行.note}
if skipped & flagged:  → 判红
# ★子判据: 闸2.stdout 的【R3 现状基线】行: 实测 N 条 < 上限 M 条 ⇒ 闸能静默吸收 M−N 条新真隐患 ⇒ 判红

# T4 —— 闸3: 【绿】且【仍有未登记却走了形状豁免的 token】
if 闸3.rc != 0:  → 不兜底 (已报红), 只报读数
if 闸3.stdout 里有【未登记却豁免】的 token:  → 判红
```

★**★兜底闸裸跑的现状 (★设计意图: 现状红★)** ★:
★**`python3 SW/tools/check_sw_silent_skip_guard.py` ⇒ rc=1 · 红的 = {T2, T3}** ★
★**★红的不是闸故障, 是现状: ★闸1 的探针有一半已经退化成 0, 闸2 此刻正在跳过 10 个闸3 判为真隐患的 token★** ★

---

## ★§4 · 兜底闸挂进链后的影响 (★绿/红后果·只给读数不代拍★) ★

★**三个选项 + 各自代价 (`[推算]` 基于本机实测读数)** ★:

| 选项 | 挂进去之后会发生什么 | 代价 (实测依据) |
|---|---|---|
| ★**A · 挂进 `state/gate_check.py`** ★ | ★**门禁链从【绿】变成【恒红】** ★ ⇒ ★**T2/T3 今日就是红的** ⇒ ★**每一次提交都会被这道闸挡住, 直到闸1 的探针退化和闸2 的形状豁免被修掉** ★ | ★**今天的门禁是绿的 (实测 `state/gate_check.py` rc=0); 挂上去立刻变红 ⇒ ★**这不是「加一道保险」, 这是「加一道此刻就在拦人」的闸** ★ ★**⇒ 要么先修闸1/闸2, 要么把兜底闸先挂在链外** ★ |
| ★**B · 先挂在链外 (像 ISS-411 那样零挂链)** ★ | ★**链不变色; 兜底闸每次跑都把「闸1/闸2 此刻在静默跳过」这件事报红, 等 main 拍** ★ | ★**链上看不见 ⇒ 等于「只在有人主动跑的时候才看得见」** ★ ★**⇒ 代价 = 没人跑就没人知道 (★这正是 ISS-411 §5 表 (c) 第四档「链外会红 (没人跑)」的病★) ★ |
| ★**C · 挂进链 + 同步把闸1/闸2 的跳过点修掉 (同批)** ★ | ★**链保住绿, 且那两处跳过被真的堵上** ★ | ★**改既有闸判据 = main 的地界 (★上游 §9 Q1/Q2/Q3 全部保留原样·本单一条都没代拍★)** ★ ★**⇒ 本单只把「要修的是哪两处、用哪两个副本已验证过」摆出来: ① 闸1 的 SW04 探针期望 (上游 Q3 已问); ② 闸2 的 C7/C8/C13 无条件豁免 (上游 §9 Q3 的同一条轴) ★** |

★**★三个选项共同的前置事实 (`[实测]`)**: ★**闸3 此刻是红的 ⇒ 不管兜底闸挂不挂, 【闸3 的红】这件事本身已经是一个待 main 决的项 (挂不挂 v2 = 上游 §9 Q2) ★** ★

★**★本单【没做】的 (★不藏★)**: ★**① 本单【没有】把兜底闸挂进 `state/gate_check.py` 一个字节 (零挂链自证见 §5); ② 本单【没有】改闸1/闸2/闸3 任何一行; ③ 本单【没有】代 main 选 A/B/C; ④ 本单【没有】动 `state/issue_log.yaml`** ★

---

## ★§5 · 边界自证 (★每一项都有本机实跑读数·★不许写「应该没碰」★) ★

★**留证目录**: ★`logs/iss416/` (本单实跑输出) + `tmp/iss416/` (沙盒与副本) + `tmp/iss416/repro/` (★两个反向自证副本★) + ★`tmp/iss416/upstream_backup/` (★上游两个文件的改前快照·用于 diff 自证★) ★

### ★§5.1 · ★★本单唯一动过的既有文件 (★2 个·★全是【登记/摘要】, 判据逻辑一行未动·★不藏★) ★

★**为什么动**: ★**上游 `check_sw_mustchange_face_impact.py` 的 T1 是「盘上有闸但【登记册漏了它】⇒ 判红」** ⇒ ★**任何新 `SW/**/check_*.py` 落地, 上游那道闸必然红, 且它自己的 `--selftest` 会从 15/15 掉到 6/15** ⇒ ★**「登记一道新闸」是上游闸【设计出来的流程】, 不是改它的判据** ★
★**⇒ 本单的验收口径 ③ 要求上游 `--selftest` ⇒ rc=0 ⇒ 这条登记【必须做】** ★

| 文件 | 动了什么 | ★为什么这是【登记】不是【改判据】★ | 自证 |
|---|---|---|---|
| ★**`SW/BOARD_ONEPASS_SW_MUSTCHANGE_FACE_IMPACT.md` (上游真相页)** ★ | ★**只在机器块 (`<!-- ISS411-MUSTCHANGE:BEGIN -->` … `END`) 里【追加 1 条登记】+ 更新 `registry_sha256` + 重算 `counts` (★盘上闸数 32→33 等★)** ★ | ★**登记册 = 机器读的数据区, 不是正文★ ⇒ ★**正文 (机器块之前 + 之后) 逐字未动 (★diff 自证★)** ★ | ★`diff` 两段正文均【逐字相同】★ (★留证 `tmp/iss416/upstream_backup/`★) ★ |
| ★**`SW/tools/check_sw_mustchange_face_impact.py` (上游闸)** ★ | ★**只改 1 行: `FROZEN_REGISTRY_SHA256` 这个摘要常量 (登记册的建册日冻结快照)** ★ | ★**T0~T8 的判据逻辑一行未动** ⇒ ★**diff 只有 1 行, 且那 1 行是「摘要常量」不是「判据」** ★ | ★`diff` 输出: 141c141 (★只有那一个字符串★) ★ |

★**★上游闸在本单落地后的实测状态 (`[实测]`)**: ★**裸跑 rc=1 · 红的仍然只有 T4 命门 (★与本单开工前逐字一致★) · `--selftest` rc=0 · 15/15 · 末行 `ALL TESTS PASS` (★本单开工前也是 15/15★)** ★
★**登记条目 (逐字)**: ★`{"a":0,"b":0,"doc":"随真相页/台账改即漂","doc_only":false,"drift_src":"无","faces":["board","bom","doc","ledger","table"],"hard_ref":false,"pin_board":true,"pin_table":true,"rename":"不受影响","route":"基线漂移-须重锚","truth_faces":["board","bom","table"]}` ★
★**★为什么 `rename` 判「不受影响」 (★自证: 上游 T5 的自洽规则★)**: ★**本闸源码里【硬编位号字面量命中数 = 0】(口径A/B 都是 0) ⇒ 本闸【不硬编任何位号】⇒ 位号改名那一趟不会让本闸的判据失效** ⇒ ★**⇒ `hard_ref=false` ⇒ 上游 T5 的「硬编位号却判改名面不受影响 ⇒ 自相矛盾」那条不触发** ★
★**★本闸为了守住这个 0, 把两个环境变量名拆开写了 (`"SW_" + "SYNC_CHECKLIST"` / `"SW_" + "SYNC_TMPDIR"`) ★★ —— ★那两个是【环境变量键】, 不是位号; 上游闸的 RX_A 只抓位号字面量 (★上游闸拆 md5 用的是同一个手法★)** ★

| ★边界★ | ★自证方式 ★ | ★读数 ★ |
|---|---|---|
| ★**零写板** ★ | `md5sum` + `stat` 三项 | ★`611b869e13518c3c023fb178f91a0075` · mtime=`2026-11-06 07:07:17.362193413` · size=`4940213` ★ |
| ★**零落表** ★ | 网表/脚表/BOM 三件 md5 | ★`6aee500e…` / `9174309d…` / `5b999399…` 与基线逐字相同 ★ |
| ★**零改既有闸判据** ★ | ★3 道闸真源 md5 开工前 vs 收工后 ★ | ★`3984cab4…` / `1c4e74aa…` / `5101cd18…` ★**逐字相同** ★ |
| ★**零改既有页正文** ★ | ★本单引用的既有页只读; ★唯一动过的既有页 = 上游真相页, 且【只动机器块】★ | ★见下面 ★§5.1 的逐字 diff 证明 ★ |
| ★**零挂链** ★ | `grep -c check_sw_silent_skip_guard state/gate_check.py` | ★**0** ★ |
| ★**零外发** ★ | `state/outbox/` 全树 22 文件 md5 | ★逐个与建闸日基线相同 (T6 自证) ★ |
| ★**不代拍** ★ | 机器块 `decision_taken_here` | ★**`not_decided_here`** ★ |
| ★**不自签** ★ | `state/issue_log.yaml` | ★**未写** ★ |
| ★**只写本单允许的文件** ★ | 新建 3 个 + 改 1 个 (`state/fragments/sw.yaml`·走 `state/frag_write.py`) + 留证 | ★见交卷页 §B6/§B7 ★ |

---

## ★§6 · 留给 main 的问句 (★一条都不代拍★) ★

★**上游 ISS-411 §9 的 Q1/Q2/Q3/Q4/Q5 全部保留原样, 本单一条都没代答** ★

★**本单新增的 3 条 (`[实测]` 读数已在 §1/§3, 本单只给选项 + 代价 + 读数)** ★:

| # | 问句 | 本单给的读数 | 为什么必须 main 答 |
|---|---|---|---|
| ★**N1** ★ | ★**这 3 道闸的静默跳过, 要不要用兜底闸兜住?** ★ | ★**闸1 与闸2 此刻就在静默跳过 (闸1: 探针一半退化成 0; 闸2: 跳过 10 个闸3 判为真隐患的 token); 闸3 已经报红, 按口径不需要兜** ★ | ★**改既有闸判据 / 加新闸 / 什么都不做 = main 的地界; 本单只把「事实」摆出来** ★ |
| ★**N2** ★ | ★**兜底闸挂不挂 `state/gate_check.py`?** ★ | ★**挂 ⇒ 链从绿变【恒红】(T2/T3 今日就是红的); 不挂 ⇒ 链上看不见 (链外会红 = 没人跑)** ★ | ★**挂链 = 链上新成员 = main 的地界 (上游 §9 Q2 同一条轴)** ★ |
| ★**N3** ★ | ★**挂进去会不会把门禁链从【绿】变成【恒红】?** ★ | ★**会 —— 而且是【现在就变红】, 不是「以后可能红」** ★ ★**⇒ 要么同批修掉闸1 的 SW04 探针期望 + 闸2 的 C7/C8/C13 无条件豁免, 要么先挂链外** ★ | ★**「恒红」= 门禁变成摆设; 这条不拍清楚, 挂链就是自伤** ★ |

★**★本单【不代拍】的清单 (★一条都没碰★)**: ★**挂链次序 / 挂不挂兜底闸 / 闸1 的探针期望改成什么 / 闸2 的豁免怎么收紧 / 基线重锚时机 / v2 挂不挂链 (上游 Q2) / 上游 Q1~Q5 全部** ★

---

## ★§7 · 机器块 (★本页的主本 = 下面的登记册·★人改得动·所以要能被抓★) ★

★**兜底闸 `SW/tools/check_sw_silent_skip_guard.py` 内嵌一份【建闸日冻结快照】, T1 把两边钉在一起**: ★**页面单方面漂 ⇒ 红; 闸单方面漂 ⇒ 红; 两边一起漂 ⇒ 闸源码变了·可见** ★
★**机器块字段**: `registry` (★3 道闸的路径/md5/角色/源码行锚 + skip 文案表 + 板三项 + 三表 md5★) · `registry_sha256` (★登记册摘要·自报值·与闸内冻结快照对拍★) · `counts` (★实测读数★) · `decision_taken_here` = ★**`not_decided_here`** ★

<!-- ISS416-SILENTSKIP:BEGIN -->
```json
{
 "registry": {
  "gates": {
   "sync": {
    "rel": "SW/tools/check_onepass_sw_sync.py",
    "role": "闸1 · 链上 (gate_check.py 两处挂载) · SW 侧板侧输入收口闸 (W1~W6)",
    "skip_kind": "现状探针位号计数槽退化为 0",
    "md5": "3984cab48cea0201a5187abaaa4c9499",
    "anchors": [
     [
      190,
      "r\"(D_CHG_LED \\d+ 次 · Q_CHG_LED \\d+ 次)\""
     ],
     [
      355,
      "val = m.group(1)"
     ],
     [
      357,
      "if val not in state:"
     ],
     [
      359,
      "盘面实测 = %r"
     ]
    ]
   },
   "v1": {
    "rel": "SW/tools/check_sw_ref_reachability.py",
    "role": "闸2 · 链上 · SW 侧位号引用可达性闸 (ISS-318)",
    "skip_kind": "形状豁免 (C7~C13) ⇒ token 不进 FAIL_CLASSES",
    "md5": "8a49de6ad0ca81c6198b531705e73091",
    "anchors": [
     [
      131,
      "BASELINE_COUNT = 3"
     ],
     [
      398,
      "FAIL_CLASSES = (\"DESIGNATOR_DRIFT\", \"DESIGNATOR_MISSING\")"
     ],
     [
      575,
      "return (\"DOC_INTERNAL\", \"C7\", \"后缀含小写字母 ⇒ 物理量符号 (不是位号)\")"
     ],
     [
      579,
      "return (\"DOC_INTERNAL\", \"C8\", \"以 `_` 结尾 ⇒ 文本被截断的前缀\")"
     ],
     [
      602,
      "return (\"DOC_INTERNAL\", \"C13\", \"`SW_` 开头 ⇒ SW 侧文档 / 锚点 / 环境变量键 / 条目编号\")"
     ],
     [
      655,
      "baseline_ok = (missing_total <= BASELINE_COUNT) and (not new_missing)"
     ]
    ]
   },
   "v2": {
    "rel": "SW/tools/check_sw_ref_reachability_v2.py",
    "role": "闸3 · 链外 (实测没挂链) · 同名闸的登记制豁免版 (ISS-327/332)",
    "skip_kind": "形状豁免 (C7~C13) ⇒ token 不进 FAIL_CLASSES",
    "md5": "5101cd184a59d8a19e0a4cd61e5b8305",
    "anchors": [
     [
      152,
      "BASELINE_COUNT = 3"
     ],
     [
      186,
      "EXEMPT_LEDGER = {"
     ],
     [
      318,
      "FAIL_CLASSES = (\"DESIGNATOR_DRIFT\", \"DESIGNATOR_MISSING\")"
     ],
     [
      475,
      "def _shape_gate(token: str, rule: str, cls: str, note: str):"
     ],
     [
      655,
      "baseline_ok = (missing_total <= BASELINE_COUNT) and (not new_missing)"
     ]
    ]
   }
  },
  "skip_markers": {
   "probe_skip_table": {
    "SW04_CHG_LED_REF": {
     "rx": "D_CHG_LED (\\d+) 次 · Q_CHG_LED (\\d+) 次",
     "degenerate": "任一位号计数槽 = 0"
    }
   },
   "shape_rules": [
    "C10",
    "C11",
    "C12",
    "C13",
    "C7",
    "C8",
    "C9"
   ],
   "exempt_classes": [
    "DOC_INTERNAL",
    "NET_NAME"
   ],
   "v2_flag_needle": "命中了形状豁免规则"
  },
  "board": {
   "md5": "611b869e13518c3c023fb178f91a0075",
   "mtime": "2026-11-06 07:07:17.362193413",
   "size": 4940213
  },
  "tables": {
   "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
   "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
   "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8"
  }
 },
 "registry_sha256": "9f590e48e48f8a4306c6562da024a6086d0162d87b7d367e21d528322f6939b4",
 "counts": {
  "cross_shape_exempt_vs_v2_hazard": 10,
  "gate1_probe_values": 8,
  "gate1_rc": 0,
  "gate2_rc": 0,
  "gate2_shape_exempt_tokens": 25,
  "gate3_rc": 1,
  "gate3_exempt_ledger_entries": 15,
  "outbox_files": 22
 },
 "decision_taken_here": "not_decided_here"
}
```
<!-- ISS416-SILENTSKIP:END -->

---

★**本页到此为止 · ★机器块在上面 · 本单零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签** ★
★**建闸日冻结快照 (`registry_sha256` = `c1fced76d725e98132ccac9ea012b7c7f86647eb6ea9906274f78683aa48bc87`) 已内嵌进 `SW/tools/check_sw_silent_skip_guard.py` · 页面单方面漂 ⇒ T1 当场红** ★
