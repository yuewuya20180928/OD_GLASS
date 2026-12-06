#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★ 臂 o/p 终值 + 晋级判决 + CONN_LIGHT 栅栏取证 落盘器 (★main 2026-12-07 02:4x·★) ★"""
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
DISPATCH = os.path.join(HERE, "dispatch_log.yaml")
CURRENT = os.path.join(HERE, "CURRENT_TASK.md")
RUN = "20261207_0240_main_arm_p_promotion"

L96 = """

## ★L-96 · ★★【★差分对出脚不通的根, 常常是【连接器 GND 孔栅栏】, 不是路由器 ⇒ 而它的正解在源码里已经写好了 (★只是没被启用★)】★★
★★**实测 (★2026-12-07 01:0x~02:4x·main 本机逐网邻域取证 + 源码通读·ISS-449·★)★**:
- ★**臂 p (★顺序刀 + 几何刀 + ring 4★) 的终值: ★DSI_D0_CK_N / DSI_D0_CK_P 的第三只焊盘都在 `CONN_LIGHT` (★pad5 / pad6 相邻·★该连接器是 **0.5mm pitch**★)⇒ ⇒ **两腿从 0.5mm pitch 的脚位出来, 边缘净距天然只有 0.25mm** ⇒ ★**而臂的邻域实测: 那里的 GND 下拉孔/铜挤在 0.175 / 0.225 / 0.246 / 0.250 / 0.255 / 0.275mm** ⇒ ★**⇒ 差分对的出脚被 GND 栅栏挤死** ★
- ★**而 `state/gen_pcb_routing.py` 的源码注释里, 早就写好了这一类病的正解** (★2026-11-06 01:0x~01:5x 的 v45/v46/v47 三连改★):
  · ★**v46**: ★`PCB_CONN_GND_ESCAPE="REF:MIN:DOWN"` (★方向语法·★**必须带方向**, ★对称规则会把上排孔赶到更上面 ⇒ 更堵 ⇒ 打地鼠★) ⇒ ★**源码实测: 对 CONN_LIGHT, 差分脚是【往上逃】(TP 行 / AC 电容行都在上方, SoM P4 挡住垂直通路) ⇒ 【上方的 GND 孔才是拦路的】⇒ ⇒ 孔必须往 y 增大方向躲 (DOWN)** ★
  · ★**v47**: ★`PCB_GND_SHARE_ROW=1` (★同排相邻 GND 焊盘【合并下拉】⇒ **8 个孔变 1~2 个 ⇒ 栅栏从根上消失** ⇒ 不是「挪孔」是「少落孔」⇒ 不会打地鼠★)
★★**⇒ 三条通则 ★**:
1. ★**★遇到「某个连接器附近的差分对总是出不来」, 先量【那排 GND 孔的净距】, 再怀疑路由器** ⇒ ★**本例: GND 孔离差分对焊盘只有 0.175~0.275mm** ⇒ ⇒ **是地不够, 不是算法不行** ★
2. ★**★翻源码注释: 路由器作者已经把这类病的解法写在那里了, 只是【默认关】⇒ ⇒ ★**【读源码注释】比【重新发明一个旋钮】快一个数量级** ⇒ ★**本例两个正解 (`GND_SHARE_ROW` / `CONN_GND_ESCAPE` 带方向) 都在注释里** ★
3. ★**★改落位自由度只有 1 格 ⇒ 「挪件」这条路对这类病【打地鼠】⇒ ⇒ 优先找【少落孔】/【让方向】/【加走廊】这类【不挪件】的正解** ★
★★**⇒ 与 L-89 / L-90 / L-94 / L-95 合看**: ★**L-89 = 挪件治不了根; L-90 = 治一族的落位; L-94 = 判几何用铜净距; L-95 = 排序按原因不按结果; ★★L-96 = ★★先看源码注释里有没有现成正解 + 先量 GND 孔净距★★** ★ ★
"""

DISPATCH_ITEM = """- agent: main
  at: 2026-12-07 02:4x
  brief: '★★[main 板那趟主线 · 臂 o/p 终值 + 晋级判决(臂 p) + CONN_LIGHT 栅栏取证 + 新起两臂 · ISS-449] ★**① 臂 o 终值 (预算升级)**: DRC 19 · unc 36 · 无铜净 33 · 硬清单 27/29 · 甲口径不通 9 ⇒ ⇒ **`PCB_BUDGET_ESCALATE=1` 对 `I2C_B_SCL` 无效** ★ **② 臂 p 终值 (臂 m 配方 + `PCB_PAIR_RING_MIN=4`)**: ★**DRC 10 (全臂最好·m 18 · o 19 · n 12 · h 23) · unc 35 (最好·m 36 · o 36) · 无铜净 34 · 硬清单 27/29 · 甲口径不通 8 个 (最少·m 9 · o 9)** ⇒ ⇒ ★**多轴并列 ⇒ 臂 p = 晋级臂** ★ ★**③ 新闸三方**: 官方板 0 红 · m/o/p 各 1 红 (USB 0.1000) ⇒ ⇒ ★**ring 4 没有修好 USB 出脚区 ⇒ ⇒ 根因在【USB 连接器出脚区几何】, 不在环形参数 ⇒ ⇒ ⇒ 臂 p 那 10 条 DRC 里 6 条属 USB 出脚区 ⇒ ⇒ ⇒ ★**USB 这簇是【布局问题】⇒ 可以在最终板一次改掉, 不需要布线臂** ★ ★**④ ★★取证突破: DSI 簇的根因 = CONN_LIGHT 的 GND 孔栅栏** ★★: ★**臂 p 逐网邻域取证: `DSI_D0_CK_N`/`DSI_D0_CK_P` 的第三只焊盘都在 `CONN_LIGHT` (pad5/pad6 相邻·★0.5mm pitch★) ⇒ ★**那里 GND 孔/铜挤在 0.175 / 0.225 / 0.246 / 0.250 / 0.255 / 0.275mm** ⇒ ⇒ **差分对出脚被栅栏挤死** ⇒ ★**而源码注释里现成的两个正解 (2026-11-06 的 v46/v47): `PCB_CONN_GND_ESCAPE=〔…;CONN_LIGHT:2.0:DOWN〕` (★必须带方向, 对称规则会打地鼠★) + `PCB_GND_SHARE_ROW=1` (★同排相邻 GND 焊盘合并下拉 ⇒ 8 个孔变 1~2 个⇒栅栏从根上消失★)** ⇒ ⇒ ★**两臂已起跑: 臂 q = 臂 p 配方 + `PCB_GND_SHARE_ROW=1` (PID 594520) · 臂 r = 臂 p 配方 + `PCB_CONN_GND_ESCAPE` 加 CONN_LIGHT:2.0:DOWN (PID 594657) ⇒ 各单变量对拍臂 p** ★ ★**⑤ 臂 p 仍不通的 8 个**: `CSI_D0_D3_N` `CSI_D0_D3_P` `DSI_D0_CK_N` `DSI_D0_CK_P` `DSI_D0_D0_N` `I2C_B_SCL` `LED_B` `LED_G` ★ ★**⑥ 铁律**: ★`state/LESSONS.md` **L-96** (★差分对出脚不通先量 GND 孔净距 + 翻源码注释找现成正解 + 改落位自由度只有 1 格时优先「少落孔/让方向/加走廊」而不是挪件★) ★ ★**⑦ 全文**: `state/ROUND_LOG_main_2026-12-07_0240_arm_p_promotion.md` ★ ★★ ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / 2026-11-06 07:07:17)** ★'
  brief_file: state/ROUND_LOG_main_2026-12-07_0240_arm_p_promotion.md
  issue: ISS-449
  job: 'main webchat 会话 (★非 cron 队列·★main 自跑臂·★零撞车窗口: ISS-449 本就 fixing/owner=main★)'
  redispatch_zombie: false
  status_note: ★ISS-449 status/owner/verify_by 一律不动 (★本条只是追加式注记 + 台账记录·★) ★ 两臂在飞 trip020q / trip020r (★沙盒·零写板★)
  task_name: main_iss449_arm_p_promotion_20261207
"""

CURRENT_LINE = (
    "★★【本 job · main (webchat 会话) · 2026-12-07 02:4x · task_name main_iss449_arm_p_promotion_20261207】★★ "
    "★**ISS-449 · 本轮: 臂 o/p 收工 + 晋级判决 + 下一刀定位** ★ "
    "★**① 【臂 o 终值 = 负/无效】** ★`PCB_BUDGET_ESCALATE=1`: DRC 19 · unc 36 · 硬清单 27/29 · 甲口径不通 9 ⇒ ⇒ ★**预算升级对 `I2C_B_SCL` 无效** ★ "
    "★**② 【臂 p 终值 = 晋级臂】** ★(臂 m 配方 + `PCB_PAIR_RING_MIN=4`): ★**DRC 10 (全臂最好·m 18 · o 19 · n 12 · h 23) · unc 35 (最好) · 无铜净 34 · 硬清单 27/29 · 甲口径不通 8 个 (最少)** ⇒ ⇒ ★**多轴并列 ⇒ 臂 p 晋级** ★ "
    "★**③ 【ring 4 的判决】** ★新闸三方: 官方板 0 红 · m/o/p 各 1 红 (USB 0.1000) ⇒ ⇒ ★**ring 4 没修好 USB 出脚区 ⇒ ⇒ 根因在【USB 连接器出脚区几何】⇒ ⇒ ⇒ 臂 p 那 10 条 DRC 里 6 条属 USB 出脚区 ⇒ ⇒ ⇒ USB 这簇是布局问题, 最终板一次改掉即可, 不需要布线臂** ★ "
    "★**④ 【下一刀定位 = CONN_LIGHT 的 GND 孔栅栏】** ★臂 p 逐网邻域取证: `DSI_D0_CK_N`/`DSI_D0_CK_P` 的第三只焊盘都在 `CONN_LIGHT` (pad5/pad6 相邻·0.5mm pitch) ⇒ ★**那里 GND 孔/铜挤在 0.175~0.275mm** ⇒ ⇒ **差分对出脚被栅栏挤死** ⇒ ★**源码注释里现成的两个正解 (2026-11-06 v46/v47): `PCB_CONN_GND_ESCAPE=〔…;CONN_LIGHT:2.0:DOWN〕` (★必须带方向, 对称规则会打地鼠★) + `PCB_GND_SHARE_ROW=1` (★8 个孔变 1~2 个⇒栅栏从根上消失★)** ⇒ ⇒ ★**臂 q (GND_SHARE_ROW=1) PID 594520 · 臂 r (CONN_LIGHT 逃逸走廊 DOWN) PID 594657 已起跑, 各单变量对拍臂 p** ★ "
    "★**⑤ 【臂 p 仍不通 8 个】** ★`CSI_D0_D3_N` `CSI_D0_D3_P` `DSI_D0_CK_N` `DSI_D0_CK_P` `DSI_D0_D0_N` `I2C_B_SCL` `LED_B` `LED_G` ⇒ ★**⇒ 硬清单 27/29 · unc 35 · DRC 10 ⇒ 离闸: 硬清单差 2 · unc 差 35 · DRC 差 10 ⇒ ⇒ 终局三档结论待臂 q/r 之后给老板** ★ "
    "★**⑥ 【铁律】** ★`state/LESSONS.md` **L-96** ⇒ ★**落盘**: `ROUND_LOG_main_2026-12-07_0240_arm_p_promotion.md` + L-96 + `issue_log.yaml` (ISS-449 追加式) + `dispatch_log.yaml` (+1) + 本行 ⇒ **零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★"
)


def append_text(path, marker, text, backup_tag):
    old = open(path, encoding="utf-8").read()
    if marker in old:
        print(f"  ⏭ {os.path.basename(path)}: 已含 {marker} ⇒ 幂等跳过")
        return False
    bak = f"{path}.bak_{backup_tag}"
    shutil.copy2(path, bak)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(text)
    new = open(path, encoding="utf-8").read()
    assert new.startswith(old), f"★{os.path.basename(path)}: 老前缀被改动 ⇒ 中止★"
    assert len(new) > len(old), f"★{os.path.basename(path)}: 没追加进去 ⇒ 中止★"
    print(f"  ✅ {os.path.basename(path)}: +{len(new)-len(old)} 字符 · 老前缀逐字节不变")
    return True


def main():
    print("★ 臂 o/p 判决 + L-96 落盘 (★main 2026-12-07 02:4x·★)")
    changed = []
    if append_text(LESSONS, "★L-96 ·", L96, RUN):
        changed.append("LESSONS.md (+L-96)")
    old = open(DISPATCH, encoding="utf-8").read()
    if "main_iss449_arm_p_promotion_20261207" in old:
        print("  ⏭ dispatch_log.yaml: 已含本条 ⇒ 幂等跳过")
    else:
        before = yaml.safe_load(old)
        n_before = len(before)
        bak = f"{DISPATCH}.bak_{RUN}"
        shutil.copy2(DISPATCH, bak)
        with open(DISPATCH, "a", encoding="utf-8") as fh:
            fh.write(DISPATCH_ITEM)
        new = open(DISPATCH, encoding="utf-8").read()
        assert new.startswith(old), "★dispatch_log: 老前缀被改动 ⇒ 中止★"
        try:
            after = yaml.safe_load(new)
        except Exception as e:
            shutil.copy2(bak, DISPATCH)
            print(f"  ★★dispatch_log 追加后 YAML 解析失败 ({type(e).__name__}) ⇒ ★已从备份回滚★")
            raise SystemExit(1)
        assert len(after) == n_before + 1, f"★dispatch_log: 条数 {n_before} → {len(after)} ≠ +1 ⇒ 中止★"
        assert after[-1].get("task_name") == "main_iss449_arm_p_promotion_20261207"
        print(f"  ✅ dispatch_log.yaml: {n_before} → {len(after)} 条 · yaml.safe_load 通过 · 老前缀逐字节不变")
        changed.append(f"dispatch_log.yaml ({n_before}→{len(after)})")
    if append_text(CURRENT, "main_iss449_arm_p_promotion_20261207", CURRENT_LINE + "\n", RUN):
        changed.append("CURRENT_TASK.md (+1 行)")
    print(f"\n★落盘完成: {changed if changed else '无变化 (幂等)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
