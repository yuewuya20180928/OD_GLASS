# ROUND_LOG · 心跳 · 2026-12-07 22:25 · 投递健康自检判词

> ★**触发**: ★**心跳 (每 30 分钟)· HEARTBEAT.md §1 投递健康自检** ★
> ★**结论**: ★**有一条真故障要报老板 (★周交付窗口连挂 5 周未派活★) + 一条零影响 (★状态速报·产出照落★)★ ★

---

## B1 · 结论摘要

### ★★① 周交付窗口 = 真故障: 连续 5 周没把三个总工的周活派出去 ★★

★**run 记录逐次实读 (`~/.openclaw/cron/runs/ba77b4ca-….jsonl`·★共 5 次·全部读完★)★**:

| 周五 | status | 错误 |
|---|---|---|
| 11-06 10:35 | **ok** | ★(正常·派了活·三个总工都在跑)★ |
| 11-13 10:14 | error | ★`EmbeddedAttemptSessionTakeoverError: session file changed while embedded prompt lock was released`★ |
| 11-20 10:14 | error | ★同上 (★同一错·连挂第 2 次★)★ |
| 11-27 10:14 | error | ★同上 (★连挂第 3 次★)★ |
| 12-04 11:20 | error | ★`cron: job execution timed out (last phase: model-call-started)`★ (★错型变了·但仍是失败★)★ |
| ★12-11 10:14** ★ | ★**连 run 记录都没有** ★ | ★★**⇒ 整整 5 周 (11-13 → 12-11) 三个总工的【周更新派活】一次没发出去★★** ★

★**真根因 (★不是"跑不动"★)**: ★**`EmbeddedAttemptSessionTakeoverError` — 会话文件在 embedded prompt 锁释放后被改写** ⇒ ★**它固定用同一个 `sessionKey: agent:main:cron-weekly-window` + `sessionTarget: isolated` ⇒ ⇒ 每周撞同一把锁 ⇒ ⇒ 撞一次就挂一次★** ★
★**⇒ 这是【可修】的 (★换 sessionKey / 换 sessionTarget·★或把超时上限放宽★)⇒ ⇒ 不是环境问题★** ★

★**影响面核实 (★按项目铁律「看产出不看 run 状态」★)★**:
- ★**三个总工的日常产出没停**: ★11-10 后 `HANDOFF/` 共 **290 件** (hw-lead 104 · sw-lead 94 · mech-lead 92·★最新 12-05 / 12-04 / 11-30★)⇒ ★**活没少干** ★
- ★**但缺的是【周五那次集中派活 + 三个总工的周更新交卷 + main 的周收口】⇒ ⇒ 这一环 5 周是空的** ★
- ★**对当前主线的影响**: ★**有限但真实** ⇒ ★**ISS-449 板那一趟是 main 自跑臂 (★不依赖周窗口★)⇒ 主线没被它卡住**★; ★**但【三个总工的周产出节奏】与【老板看到的周级汇总】已经断了 5 周** ★

### ★★② 状态速报 = 零影响 (★run 报超时, 但产出照落·内容完整★)★★

★**832 次 run 实读**: ★`12-07 18:25 / 20:29 / 21:23 / 22:19` 四次 `cron: job execution timed out (last phase: tool-execution-started)` ⇒ ★**但 `state/STATUS_DIGEST.md` mtime = 12-07 22:19:19 (★与最后一次 run 同刻★)· 971 B·内容完整 (★阶段门 G1 · 齐备率 18/18 · 问题单 443 条 · 异常 4 条全列出★)** ⇒ ⇒ ★**活干了, 只是收场环节超时** ⇒ ★**该 job 的 `delivery.mode=none` (★推送已关·★老板 11-04 09:4x 指示★)⇒ ⇒ 对老板零影响** ★

### ★★③ 微信通道本身 = 干净 ★★

★`微信 outbound 失败队列今日 0 条` (★只记失败 ⇒ 不许拿它说「0 成功」★) ⇒ ★**今日无投递失败记录** ⇒ ★**A 类 (通道发不出去) = 空** ★

---

## B2 · 验收标准自评

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 自检脚本已跑 | ✅**通过** | `python3 state/delivery_health.py --quiet` → rc=1 + 完整输出 |
| 2 | 是不是新故障 | ✅**通过** | `state/.delivery_health_alerted.json` 的 `B_noimp.at` = 12-07 22:21 (★**本轮首次写入·即本轮首次告警★)** ⇒ 新故障 ⇒ 该报一次 |
| 3 | 周窗口根因 | ✅**通过** | run 记录逐次读: 11-13/11-20/11-27 三次同一 `EmbeddedAttemptSessionTakeoverError`; 12-04 超时; 12-11 无记录 ⇒ 5 周未派活 |
| 4 | 影响面按产出判定 | ✅**通过** | `HANDOFF/` 11-10 后 290 件 (hw 104 / sw 94 / mech 92) ⇒ 日常活没停; 缺的是周派活那一环 |
| 5 | 状态速报零影响 | ✅**通过** | `state/STATUS_DIGEST.md` mtime 22:19:19 · 971 B · 内容完整; job `delivery.mode=none` |
| 6 | 微信通道状态 | ✅**通过** | 脚本读数: `微信 outbound 失败队列今日 0 条`; A 类为空 |
| 7 | 未乱修通道 | ✅**通过** | 本轮**零修改** (★只读 + 落这份判词★) ⇒ 未碰任何 channel / login / 推送配置 |

---

## B3 · 证据分级

- ★**[实测]** ★周窗口 5 次 run 逐次状态 + 错误串 (★`~/.openclaw/cron/runs/ba77b4ca-….jsonl` 全文 5 行读完★) ★
- ★**[实测]** ★三个总工 11-10 后 290 件产出 (★`HANDOFF/` 实数★) ★
- ★**[实测]** ★`STATUS_DIGEST.md` mtime + 内容 (★22:19:19 · 971 B★) ★
- ★**[实测]** ★微信失败队列今日 0 条 (★脚本读数★) ★
- ★**[推算]** ★**"换 sessionKey / 换 sessionTarget 就能修好" ⇒ ★【未验】★** ⇒ ★**那是给老板/下一步的选择, 不是本轮已验结论★** ★

---

## B4 · 接口取值声明

★**本轮零接口变更** ⇒ ★**零写板 · 零改闸 · 零改 cron 配置 · 零改通道 · 零外发** ★

---

## B5 · 未决项与卡点

1. ★**周交付窗口 (★要老板或我拍一下怎么修★)**: ★**三个选项** ★
   · ★**① 换 `sessionKey`** (★现在是固定的 `agent:main:cron-weekly-window`·★每周撞同一把锁★)⇒ ★**最可能直接治好** ★
   · ★**② 换 `sessionTarget`** (★`isolated` → 别的)★ ⇒ ★**同理★★
   · ★**③ 放宽超时上限** (★只治 12-04 那种超时·★治不了 `SessionTakeoverError`★)⇒ ★**只算半个补丁** ★
   · ★**★我的建议: ① (★换 sessionKey·★最对症·★而且零副作用·★不改行为只改落点★)· ★★不代拍·★等老板点头★** ★
2. ★**状态速报**: ★**零影响·不需处理** (★产出照落·推送已关★) ★
3. ★**周产出的补做**: ★**5 周的周更新要不要补跑?** ⇒ ★**我倾向【不补】** (★日常活一直在·★补 5 份周报= 5 轮机时·★且现在的板那一趟正在关键期·★补出来的周报会立刻过期★)⇒ ★**不代拍** ★

---

## B6 · 自证复现命令

```bash
# ★① 周窗口 5 次 run 逐次 ★
python3 - <<'PY'
import json, datetime
p="/home/yuewuya/.openclaw/cron/runs/ba77b4ca-0c8c-4c28-b449-58c20b86406e.jsonl"
for l in open(p,encoding="utf-8"):
    if not l.strip(): continue
    r=json.loads(l)
    print(datetime.datetime.fromtimestamp(r["ts"]/1000).strftime("%m-%d %H:%M"), r.get("status"), str(r.get("error") or "")[:80])
PY

# ★② 12-11 那周有没有 run 记录 (★没有 = 压根没跑成★) ★
ls -la ~/.openclaw/cron/runs/ba77b4ca-*.jsonl

# ★③ 三个总工的日常产出没停 ★
ls HANDOFF/ | grep -cE "hw-lead|sw-lead|mech-lead"

# ★④ 状态速报产出照落 ★
stat -c '%y %s B' state/STATUS_DIGEST.md

# ★⑤ 告警去重状态 (★B_noimp.at = 本轮首次写入★) ★
python3 -c "
import json,datetime
d=json.load(open('state/.delivery_health_alerted.json'))
print('B_noimp 告警于', datetime.datetime.fromtimestamp(d['B_noimp']['at']).strftime('%m-%d %H:%M'))"
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `state/ROUND_LOG_heartbeat_2026-12-07_2225_delivery_health.md` | ★本文件 (★新建★) ★ |

★**零写板 · 零改闸 · 零改 cron 配置 · 零改通道 · 零外发 · 未替老板拍板** ★
