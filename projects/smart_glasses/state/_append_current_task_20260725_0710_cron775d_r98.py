#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
moli (项目总工) 2026-11-25 06:2x~07:1x · job 775d9893「ARS45 继续执行后继计划」
★追加本轮口径到 state/CURRENT_TASK.md (★追加式·老字一字未删★) ★
"""
import os
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.join(HERE, "CURRENT_TASK.md")

BLOCK = """
★★**【本 job · cron 775d9893 · 2026-11-25 06:24~07:1x r98 · 本轮口径 (★追加式·老字一字未删★)】★★** ★**`state/advance.py --json` = internal **0** / approvals **0** / decisions **39** / waiting **0** (★rc=1 = 「无可派内部活」的正常信号★) ⇒ 本轮 **派 0 条 · 签 0 条 · 建 1 闸 · 修 1 处决策面缺陷** ★ ⇒ ★**① 【派 0 条 · 真因 = 三个槽位被 PCB 线【纯分析】单占住 (★不是僵尸·不是队列真空★)】** ★**`internal: []` 的机械原因 = 三个 agent 各有一个在飞写会话 ⇒ 铁律「一个 agent 同时只允许一个写会话」⇒ 本 job 不抢·零撞车窗口** ★ ⇒ **本机实读**: ★`fixing` 单 = 3 (`ISS-414` hw-lead · `ISS-415` mech-lead · `ISS-416` sw-lead·★派于 06:40★) · ★三个写会话全在 `running` (hw-lead `27cade9e` / mech-lead `7084c294` / sw-lead `1a936764`·★起 06:31~06:33★)★ ⇒ **三个单全是 PCB 线·纯分析·零写板 (三份 brief 逐条含「零写板/零落表/零挂链/不代拍」) ⇒ 合「板只改一次」纪律 ① ⇒ 本 job 零派 = 合纪律, 不是偷懒** ⇒ ★**真动板那一趟 (位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 45→0 + Gerber/投产包重出) 必须同一次做完 ⇒ 不在本 job 派活范围** ★ ★ ★**② 【★本轮实测发现 + 修掉一处【幽灵待拍项】: 老板答完面 ⇒ 待拍板清单不归零★】** ★**待拍板 39 条里, `mech_mat_nose_pad_criteria` (ISS-024 鼻托压力/镜腿压力分布/佩戴稳定/可佩戴时长 4 项判据) ★**在一页页整页正文里 grep 命中 0** ★ ⇒ ★**老板在面上看不见它** ★ ⇒ ★**沙盒实测 (逐字复刻 `advance.py` 的 decisions 段闭合逻辑): 只代录【面上第 21 行列出的 2 个 key】⇒ 清单 39→37 ⇒ 它仍挂 ⇒ 老板答完了清单却不归零 (⇒ 老板永远觉得"还有事没答完" + 那条他连在哪儿都看不见) ; 代录【3 个 key】⇒ 39→36 ⇒ 三孪生全闭** ★ ⇒ ★**三条孪生同源性**: 三条都在 `mech.yaml` 的 `needs_open_ledger` 里, `owner` 全是 `boss (经项目总工)`, `board` 全是 N (`proto_wear_criteria` 夹持力/配重分布/鼻梁压感 · `proto_b4_reliability_kit` T-13/T-14 器具 · `mech_mat_nose_pad_criteria` 鼻托压力/佩戴稳定/可佩戴时长) ⇒ 语义上本就是【一件事】⇒ 本该在同一行 ⇒ 面上只列 2 条 = 漏了第 3 条** ★ ⇒ ★**修法 (追加式·零改老字): 在 §㋁ 追加 §㋀-3 第 21 行的【唯一权威版本】, 把该 key 补进 need key 列, 建议默认值一格逐字沿用老值 (★零新增建议值·零处写成已决定★) ⇒ 修后新闸裸跑 T1 39/39 + T2 仍挂 0 条** ★ ⇒ ★**落表纪律 (给下一轮 main): 老板回第 21 项那行后必须【同组全录】三个 key, 且只写 main 自己的 `pm.yaml` (needs_from + decision) ⇒ merge.py L303 跨分片同 key 规则会让 mech.yaml 那三条自动判 answered ⇒ 零写别的 agent 分片** ★ ★ ★**③ 【★新建闸 `state/check_boss_decision_onepager_closure.py` · 老板拍板面·闭环闸★】** ★**为什么必须有: "面上少列一条" 靠人读是读不出来的 ⇒ 必须每次实算「老板把面上看得见的全答了 ⇒ 待拍板清单归零了吗」** ★**四条判据**: ★**T0** 复刻 == `advance.py --json` (★条数+key 集合★·防复刻漂移★) · ★**T1 覆盖** 每条待拍板 key 必须在页面的【表格行】里 (★只在散文里不算★) · ★**T2 闭环 (主判据)** 模拟「老板答完面上看得见的」⇒ 清单必须归零 · ★**T3 可回** 每条 key 都要能被落表器 `locate()` 定位★ ⇒ ★**另加两条口径自证**: ★**T0b** 本闸 `locate()` 复刻 must == 真落表器 `locate()` (★分片+section 全同★) + ★**边界**: 板 md5 前后一致 + 零挂链 (`grep -c` = 0)★ ★**读数**: ★**裸跑修后 rc=0** (T0/T1/T2/T3/T0b 全绿) · ★**`--selftest` rc=0 末行逐字 `ALL TESTS PASS` · 7 条用例 7 通过 0 失败 (正向 1 + 反向 3 + 边界 3) ⇒ 每条反向用例都真能把它打红** ★ ⇒ ★**三条硬边界**: ①只读零写盘 (唯一写动作是自测夹具, 落在项目内 `tmp/onepager_closure_sbx/`) ②**零挂链** (★挂不挂链是 main 的地界·本轮【没挂】⇒ 下一轮要么挂要么写清为什么不挂★) ③沙盒只写项目盘 (零系统 `/tmp` 写入)★ ★ ★**④ 【B 段 approvals 恒空 ⇒ `state/outbox/` 19 份 .md + NO_OUTBOUND_POLICY (★政策: 一律不发·只留档★) ⇒ 零外发·未发任何信·未联系任何供应商·未下任何采购单】** ★ ★ ★**⑤ 【核验 5 连本轮实测 rc】** ★**merge 0** (★产出 942 · 阻塞 43 高危 33 · 未闭合需求 493→500 · 冲突 0 · 健康度 red★) · ★**gate_check 0** (★**Q1 18/18** · 钉板闸①~⑩ 全绿 · 缺口 3 条全是「等另一个总工」★) · ★**issue_check 1** (★411 条 · 逾期 19 · **全是既有逾期老账·本轮零新增**★) · ★**stage_gate 1** (★当前 **G1** · 还差 **1** 项 = PCB 布线 unconnected 45→0 (DRC 0 已达标) · **G1a 还差 2 条** = G1a-4 (`D_ESD_USB_D` 仍 2 焊盘 ⇒ W-2 未落表) + G1a-8 (关机语义/负载开关 ⇒ SD-1+LS-1 未签收)★) · ★**daily_check 3** (★三条老账: 问题闭环门 19 条 / `check_pcb_nets` rc=1 / `chain_gate` rc=1 ⇒ **后两条就是板那一趟本体·不许单独擦**★ ⇒ 自测 7 个守卫全绿★) ★ ⇒ ★**⑥ 【板面零变化 (三证)】** ★**板 `611b869e13518c3c023fb178f91a0075` / 4940213 / mtime ns `1793920037362193413` ⇒ 19 天逐字节未动 ⇒ **G1 仍开, 不许投板** ★ ⇒ ★**⑦ 【落盘 5 件】** 新闸 `state/check_boss_decision_onepager_closure.py` (新·只读·零挂链·自测 7/7) · 落账脚本 `state/_apply_20260725_0640_cron775d_r98_fix_onepager_twin_closure.py` (新·追加式·CAS 守卫·修法有效性自证) · `DECISION_ONE_PAGER_2026-11-22.md` (★追加 §㋁·**前 367,457 字节 md5 逐字未变** = `614291aeff56ab0cca2fcd636acc5406`·367,457 → 380,683 B★) · `logs/cron775d_r98/gate_after_fix.txt` (新·新闸修后裸跑留证) · `PROGRESS_SNAPSHOT.md` (★本地快照 07:08 rc=0★) ⇒ **零外发 · 零写板 · 零落表 (网表/脚表/BOM 三 md5 未变) · 零落账 (未写 issue_log/dispatch_log/任何分片) · 零改既有闸判据 · 零改既有脚本 · 零改既有页正文 (只追加) · 零挂链 · 零写别的 agent 的分片 · 未替老板拍板 · 不改 PROJECT_TRACKER §0** ★ ⇒ ★**GitHub: 本 job 不推 (★由 5 小时同步 job 负责★) ⇒ 只落本地快照** ★ ★ ⇒ ★★**【下一轮 (07:2x) 盯】** ★**① ISS-414 / ISS-415 / ISS-416 交卷 ⇒ main 独立复核签字 (查杀点: 交卷页在盘 + 自有分片命中 ≥5 + ★**新闸 `--selftest` rc=0 末行 `ALL TESTS PASS`** + `state/gate_check.py` rc=0 · Q1 18/18 + 板三证未动 + merge rc=0★) ★ **② ★**新闸 `check_boss_decision_onepager_closure.py` 挂不挂链? (★建议挂进 `state/gate_check.py` 的 EXTRA_GATES: 裸跑 rc=0 不假红, 耗时 ~1s, 且它是唯一能守住「老板面不漏项」的机器闸·零挂链的闸 = 又一个没人跑的闸 (同 ISS-388 病)★) ⇒ 挂不挂是 main 地界 ⇒ **下一轮要么挂、要么写清为什么不挂** ★**③ 三条在飞单交卷后 ⇒ 三个槽位空出 ⇒ `internal` 大概率仍空 (★台账 16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外★) ⇒ **本 job 不开新单 (★开单归兄弟 job `fb67af40` 的地界·两 job 同开 = 撞 R18★)** ★**④ 老板回第 21 项那行 ⇒ ★**落表必须【同组全录】三个 key, 且只写 main 自己的 `pm.yaml` (needs_from + decision) ⇒ merge.py L303 跨分片同 key 规则自动闭掉 mech.yaml 那三条 ⇒ 零写别的 agent 分片** ★**⑤ 巡检那 2 条红 = 板那一趟本体·不许单独擦** ★**⑥ 板框第一问仍未答 (甲 demo 台架板 / 乙 产品内板 ⇒ `boss_u1_upper_axis_board_trip_physical_product`·回函先跑 `state/board_decision_reply_mapper.py` 撞码当场拒收) ⇒ 本 job 不代拍** ★**⑦ 本 job 不发任何信** ★ ★
"""


def atomic_write(path, content):
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main():
    with open(CT, encoding="utf-8") as f:
        old = f.read()
    bak = CT + ".bak_20260725_0710_cron775d_r98"
    shutil.copy2(CT, bak)
    atomic_write(CT, old.rstrip("\n") + "\n" + BLOCK)
    with open(CT, encoding="utf-8") as f:
        new = f.read()
    assert new.startswith(old.rstrip("\n")), "★老字被改动 ⇒ 中止"
    print("★ CURRENT_TASK.md: %d -> %d B (bak: %s)" % (len(old), len(new), os.path.basename(bak)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
