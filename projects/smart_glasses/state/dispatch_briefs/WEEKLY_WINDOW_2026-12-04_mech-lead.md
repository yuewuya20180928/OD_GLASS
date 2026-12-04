【ARS45 · 周交付窗口 (2026-12-04 周五) · 项目总工 moli 派 · agent=mech-lead · 角色=结构总工(带散热)】

★背景一句话: 项目当前主线是「板那一趟」(ISS-449 · owner=main · status=fixing · due 2026-12-05)。
  ★2026-12-04 09:4x 的 J-2 判决 = **不达标** (沙盒臂 REJECT · 候选臂只通 8/21 · 基线臂 10/21 · DRC 0 是缩线宽买来的)
  ⇒ **两件待老板裁** 已写进 `tmp/iss448/ISS448_J2_HANDOFF.md §5`。
  ★**你本周的任务 = 周更新落盘 + 自证**, 不是新开主线, 也不是替 main 干活。

──────────────────────────────────────────────
0) 开工前先对齐状态 (两条命令, 各跑一遍)
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 state/merge.py --for mech-lead          # 谁在等我 / 我欠谁 / 有没有冲突
python3 state/frag_write.py --show --agent mech-lead   # 我自己分片现在长什么样
```
★merge 里已经有的答案**不要重复写**; 你要问的事先确认 STATE.yaml 里真的没有。

★硬边界 (违反 = 数据静默蒸发, 项目已栽过)
1. 写分片**只能**用 `python3 state/frag_write.py --agent mech-lead` (原子写);
   ★**禁止** `open(p,"w")` / `yaml.safe_dump` 直接覆盖分片。
2. 写 issue_log.yaml **只能**用 ★**新工具**★ `python3 state/issue_edit.py --patch <你的patch文件>` (★2026-12-04 新建★):
   它带 flock 独占锁 + **锁内重读** + 原子替换 + 回读自证, 并且会**拒写** "verify_by == owner"。
   ★★**不许自己 open('state/issue_log.yaml','w')** ★★ —— 那文件 **6.5MB / 442 条**,
   三个总工并发 read-modify-write 会**互相整段覆盖** ⇒ 静默丢数据 ⇒ 与 10-25 分片丢数据是同一个病。
   ★patch 文件放 `state/issue_patches/2026-12-04_mech-lead.yaml`, 格式:
   ```yaml
   agent: mech-lead
   run_id: 2026-12-04_weekly_mech-lead
   updates:
     - id: ISS-XXX
       set:
         status: fixing          # 或 fixed
         verify_by: main         # ★必须另一个总工或 main★
         fix_ref: "HANDOFF/...#§B2"
       append_note: "2026-12-04 mech-lead 周窗口: 一句话结论"
   ```
   ★**新建 issue** (老条目里没有的) 走 `_apply` 脚本: ★照抄 `state/_apply_20261204_0610_main_open_iss448.py`
   (yaml.safe_load → 改 → shutil.copy2 备份 → tempfile+fsync+os.replace → 回读自证)★。
3. 只写: 自己的分片 / **owner == mech-lead** 的 issue / 自己的产出目录 / 自己的交接单。
4. 不许改: `PROJECT_TRACKER.md` (尤其 §0 锁死变量表) / `STATE.yaml` / 别人的分片 / 别人的 issue。
5. 不许对外联系 (邮件/询价/采购一律经项目总工); 草稿放 `state/outbox/` 即可。
6. 本窗口期间**不接临时活**, **不另开写会话** (两个写会话互相覆盖分片, last-writer-wins 丢更新)。
7. ★不许自签台账 / 不许代老板拍板 / 不许改既有闸的判据 / 不许拿推算冒充实测。

──────────────────────────────────────────────
★四件事 (交卷标准)
① **分片更新** (frag_write.py 原子写)
   - status: `--status 'phase=... progress_pct=N health=green|yellow|red summary="一句话说清你现在到哪了"'`
   - answers: 本周新增的答复 `--add-answer 'key=<对方的need key> to=<对方id> value="..." ref="<产出文件/章节>"'`
     ★key **必须**和对方 needs_from 里的 key 对得上, 合并器靠 key 配对, 对不上等于没答。
   - interface_claims: 新增或变更 `--add-claim 'key=... value="<规范短值>" note="..."'`
     ★**变更必须写清 旧值→新值** (不写合并器不会替你纠错)。value 必须是**短规范值**, 不写散文。
   - needs_from: 需要别人配合的 `--add-need 'key=... to=... item="..." since=2026-12-04 due=2026-12-11'`
     ★**waiting_on + due 必填**: to=别人 ⇒ waiting_on=对方; to=main/boss ⇒ 写清等谁。
   - 本周新增产出: `--add-artifact 'path=<相对项目库的路径> summary="..." kind=<文档|代码|数据|测试>'`
   ★窗口开始时基准 (你要报增量): answers=90 条 / interface_claims=492 条 / artifacts=281 / needs_from=276 / blockers=12
   ★★mech-lead 特别提醒: ★结构侧是「板那一趟」J-2 判决里**两件待老板裁**之一的上游
   (★"C4 遗留清单 vs T6 判据" 互斥 · ★"必须布通 21 行"在当前布局下不成立★) ⇒ ★**你这周最该给的是: 结构侧有没有一条
   ★不依赖"布通 21 行"的排期口径** (★减行 / 改判据口径 / 分级放行 / 换布局★) —— ★但**不许你自己拍**, 挂 main+老板★。
   ★**顺带**: 板侧项 42 条与结构侧判据的**跨域差集** (ISS-442) 与 **结构侧验收链红项** (ISS-444) 你已交卷 ⇒ ★**这周报"还剩什么"即可★。

② **issue_log.yaml**: 更新 owner == mech-lead 的 issue
   ★你名下当前 **open=0 · fixing=0 · deferred=3** (其余 verified/closed)。
   ⇒ 所以第二件事是:
   (a) 逐条核 deferred 且已逾期 (due < 2026-12-04) 的这些, **本周必须给结论** (关闭 / 改 due / 写清为什么关不掉):
     · ISS-066 (due 2026-11-16) — 测量清单补 H14 (temple_cage 上的 ⌀2.4 PCB 定位间隙孔独立量测行) + measurements.yaml 索引同步
     · ISS-076 (due 2026-11-16) — 新容量口径的尾巴 3 处 (3.1 对标表重量分两配置 / verify_budget.py 的 DOC_WEIGHT 同步 / 1.6.2-1.6.3 标题)
     · ISS-103 (due 2026-11-16) — ★镜框开导光孔/导光柱 (充电灯装充电板靠 Type-C 座, 老板拍板关机时充电灯要亮)
   (b) 本周新发现的真问题 ⇒ 登记成 issue (老条目改用 issue_edit.py; 全新条目走 _apply 脚本)。
   (c) 你正在修的 ⇒ status=fixing; 修好 ⇒ status=fixed, **必须填 fix_ref** (指向你的产出文件+章节, 别人能一条命令复算)。
   ★★**verify_by 必须填另一个总工或 main** —— ★自己修的必须别人验★; verify_by==owner ⇒ **issue_edit.py 直接拒写**。
   ★`verify_result` / `verify_date` **只能由 verify_by 那一侧写** ⇒ 你写 fixed 时这两个**留空**。
   ★**只许改 owner == mech-lead 的条目**, 别人的一行都不许碰。

③ **交接单**: 在**你最新那份交接单末尾**追加「本周进展」小节 (★B1-B6 结构一个字不许改/不许重排/不许删原行★)
   路径: `HANDOFF/2026-11-30_mech-lead_ISS444_结构侧验收链红项归零.md`
   追加小节沿用老体例四段:
   `§ 本周新增 needs` / `§ 本周新增产出` / `§ blockers 变化` / `§ 边界声明 (改了什么 · 没改什么)`
   ★**不要新建交接单文件** —— ★新建一份缺块的文件会让 Q1 齐备率判【真倒退】(gate_check 的 pick_handoff 规则)★。
   ★顺手把你这周的**关键数字**追加进原 B1/B2 块 (只**追加**行, 不许删原行)。

④ **交付前自证** (必须实跑, 把输出贴进回复)
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 state/merge.py        # ★★rc 必须 = 0 (rc=2 = 快照不完整, 自己修到 0 再交)
python3 state/gate_check.py   # ★贴 Q1~Q4 数字 (★这脚本现在要跑 ~200s, 不是卡死了, 耐心等★)
```
★merge rc ≠ 0 = 没写对, **别交**, 回去查自己那个分片。

★交付要求
- 至少覆盖上面每条 issue 的状态变化 —— ★**你可以补充我没要求但你觉得关键的** (超出 = 总工的盲区, 加分项)★。
- `[推算]` 不许冒充实测; 没数据就写 `[0数据]`, **不要编**。
- 你报的每个数都要能被别人**一条命令**复算。
- 三个总工之间**不做直接沟通** (老板 10-25 硬规则) ⇒ 要对齐就写 needs_from, 不要 `sessions_send` / `openclaw agent` (会被守卫拦, exit 126)。

★回复格式 (严格 **≤5 行**, 不要客套不要展开)
```
status: <phase> / <progress_pct>% / <health>
answers新增: <n> (累计 <m>)
claims总数: <n> (本周 +k)
未闭环issue: <n> (IDs: ...)
merge rc: <rc> | gate: Q1 <..> Q2 <..> Q3 <..> Q4 <..>
```
