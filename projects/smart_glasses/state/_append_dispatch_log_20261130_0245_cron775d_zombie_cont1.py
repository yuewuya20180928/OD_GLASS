#!/usr/bin/env python3
# ★★2026-11-30 02:4x main (cron 775d9893): 把【僵尸 fixing 回收 · cont1】两条追加进 dispatch_log.yaml
#   ★**为什么追加 (★零抄任何 agent 报告★)**:
#     ISS-428 (sw-lead)  上一趟 session 70fe0370-… 死于 02:38:12 (sessions status = failed · transcript 末行 = compaction 后静默)
#     ISS-429 (mech-lead) 上一趟 session f2e3b937-… 死于 02:35:49 (sessions status = timeout · transcript 末行 = Aborted)
#     ⇒ 两条【不是空壳】(都真跑了两千多秒) 但【都没交卷】⇒ 台账卡在 fixing
#     ⇒ ★**advance.py 的 internal 段只列 status=open ⇒ 队列 job fb67af40 永远看不见它们 ⇒ 只有本 job 能收** ★
#   ★**为什么 status 保持 fixing (★不落 open★)**: 铁律⑩-i ⇒ 零撞车窗口 ⇒ advance.py 看不见 ⇒ 任何 job 都不会重复派
#   ★**铁律**: 只 append 本文件自己的两条 ⇒ 零改他人条目 (★不重排全文件·不 yaml.dump 重写★)
import io
import os
import shutil
import sys

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dispatch_log.yaml")
BAK = LOG + ".bak_20261130_0245_cron775d_zombie_cont1"

# ★★YAML 纪律: 含 ": " (冒号+空格) 的标量必须用单引号包起来 ★
#   (★本轮实测: 裸标量里写「本趟续跑: 已落 …」⇒ yaml.safe_load 直接 ScannerError "mapping values are not allowed here" ⇒ 已回滚重写★)
ENTRY_429 = """- issue: ISS-429
  agent: mech-lead
  at: '2026-11-30 02:4x'
  brief: '★★[续跑 cont1 · 僵尸 fixing 回收] 上一趟 spawn (session f2e3b937-779a-4115-9090-f8bbb8cc1cb1) 于 2026-11-30 02:35:49 被掐死 (transcript 末行 = Aborted · sessions status = timeout) ⇒ ★**不是空壳 (真跑 2269 秒) 但【没交卷】**⇒ 本趟续跑: 已落 MECH/check_optionc_c2_layer_cost.py (77224 B · 02:31) 接着改, 真相页 + 交卷页 + 自有分片三件从零做 ★★纯查证 + 纯分析 + 新建真相页 + 新建机器闸 (零写板·零落表·零改既有闸·零改既有页正文·零外发·不代拍) ⇒ 合「板只改一次」纪律 ①★★'
  brief_file: state/dispatch_briefs/ISS-429_mech_optionc_c2_layer_cost.md
  job: 'cron 775d9893 (ARS45 继续执行后继计划) · ★2026-11-30 02:4x · ★**status 保持 fixing (★不落 open★) ⇒ advance.py 的 internal 段看不见 ⇒ 队列 job fb67af40 只派 open 单 ⇒ 僵尸 fixing 只有本 job 能收** ★ · ★**命令存在性守卫 python3 state/check_brief_commands.py --brief-file rc=0** ★ · ★**三与判据实测: transcript 在盘 + 末行 Aborted + 零产物 (state/fragments/mech.yaml mtime 仍 00:40 未动) ⇒ 判「不在飞」** ★'
  status_note: ★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★
  task_name: advance_iss429_cont1
  dispatched_at: 2026-11-30 02:4x
  redispatch_zombie: true
  carried_over_from: '★★上一趟 01:5x 由本 job 派 (taskName=advance_iss429) ⇒ 02:35:49 被掐死 (Aborted) ⇒ 按 state/ZOMBIE_FIXING_WATCHLIST.md 的「续派三前置」: (a) mech-lead 名下无活的写会话 (上一趟已终止 + ISS-426/ISS-423 皆 done) 通过 (b) 复用同一份 brief + 开头补「上一趟已死 · 已落哪一件 · 交卷三件从零做」说明 通过 (c) status 保持 fixing 不落 open 通过** ★'
"""

ENTRY_428 = """- issue: ISS-428
  agent: sw-lead
  at: '2026-11-30 02:4x'
  brief: '★★[续跑 cont1 · 僵尸 fixing 回收] 上一趟 spawn (session 70fe0370-4107-4064-95d4-bdd576f4f5ee) 于 2026-11-30 02:38:12 死掉 (sessions status = failed · transcript 末行 = compaction 事件后静默) ⇒ ★**不是空壳 (真跑 1963 秒 · 已写 thinking 计划) 但【四项交付物一件都没落】**⇒ 本趟从零做 (★并加一条纪律: 每做完一件立刻落盘 ⇒ 上次就是这么全丢的★) ★★纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 本闸常量更新 (零写板·零落表·零改既有闸·零改既有页正文·零外发·不代拍) ⇒ 合「板只改一次」纪律 ①★★'
  brief_file: state/dispatch_briefs/ISS-428_sw_c4_bucket_source_dedup.md
  job: 'cron 775d9893 (ARS45 继续执行后继计划) · ★2026-11-30 02:4x · ★**status 保持 fixing (★不落 open★) ⇒ advance.py 的 internal 段看不见 ⇒ 队列 job fb67af40 只派 open 单 ⇒ 僵尸 fixing 只有本 job 能收** ★ · ★**命令存在性守卫 python3 state/check_brief_commands.py --brief-file rc=0** ★ · ★**三与判据实测: transcript 在盘 + 末行静默 33 分钟 + 零产物 (SW/tools/build_c4_bucket_table.py 不在盘 · check_sw_unc45_fw_usage.py mtime 仍 00:05 · state/fragments/sw.yaml mtime 仍 01:16) ⇒ 判「不在飞」** ★'
  status_note: ★台账 status 保持 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再给该 agent 派活 ⇒ 零撞车窗口★
  task_name: advance_iss428_cont1
  dispatched_at: 2026-11-30 02:4x
  redispatch_zombie: true
  carried_over_from: '★★上一趟 01:5x 由本 job 派 (taskName=advance_iss428) ⇒ 02:38:12 死于 compaction 后静默 (failed) ⇒ 按 state/ZOMBIE_FIXING_WATCHLIST.md 的「续派三前置」: (a) sw-lead 名下无活的写会话 (上一趟已终止 + ISS-427/ISS-424 皆终态) 通过 (b) 复用同一份 brief + 开头补「上一趟已死 · 零交付物 · 从零做」说明 + 并回填 main 02:05 那条追加实测 (T5 收窄 + T6 常量) 通过 (c) status 保持 fixing 不落 open 通过** ★'
"""


def main():
    if not os.path.exists(LOG):
        print("FAIL: dispatch_log.yaml 不存在")
        return 2
    before = os.path.getsize(LOG)
    with io.open(LOG, encoding="utf-8") as f:
        txt = f.read()
    # ★**幂等**: 已有同 issue + 同 task_name 的条目就不重复追加 ★
    if "advance_iss429_cont1" in txt or "advance_iss428_cont1" in txt:
        print("SKIP: cont1 条目已在盘 (幂等)")
        return 0
    if not txt.endswith("\n"):
        txt += "\n"
    shutil.copy2(LOG, BAK)
    with io.open(LOG, "w", encoding="utf-8") as f:
        f.write(txt + ENTRY_429 + ENTRY_428)
    after = os.path.getsize(LOG)
    print("OK: dispatch_log.yaml %d → %d B (+%d) · 备份 %s" % (before, after, after - before, os.path.basename(BAK)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
