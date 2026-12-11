#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
state/_week_20261211_sw-lead_blockers.py
=====================================================================
★2026-12-11 周窗口 (sw-lead) · ★blockers 15 条逐条复核★
=====================================================================
★★**纪律** ★:
  ★**只写 state/fragments/sw.yaml** ⇒ ★**走 `state/frag_write.py` 的 `update_fragment()`** ★
  (★内部 tmp + fsync + os.replace ⇒ 并发下合并器永远读到完整文件★) ★
  ★**15 条 blocker 一条都不删** ⇒ ★**只改 desc (追加本周复核结论) + 改 severity (仅在有实据时升级/降级)** ★
  ★**升级/降级必须写清依据** ⇒ ★**不许凭感觉调** ★

★★**本周复核的三条原则 (★沿用上周口径★)** ★:
  ① ★**卡点要写清【卡在谁那里】** ⇒ 【板不可达】/【老板拍板】/【main 裁决】/【老板器材】 分类别混 ★
  ② ★**本周有实质进展的 ⇒ 写进展; 本周无进展的 ⇒ 老实写"本周无进展"** ⇒ ★**不许灌水** ★
  ③ ★**新增的发现 ⇒ 走 needs_from (已在别处登记) 不塞进 blocker** ⇒ ★**免得同一件事两处记·口径漂移** ★

★★**本周 blocker 变化摘要 (★真实的两条升级 + 一条新卡点★)** ★:
  ★**SW-MODEL-B1 升级 high → critical** ★: ★**许可隔离只在工具层生效, CLI/exec 层有 4 处可绕开,
    且 ISS-263 旗舰产物已字节级溯源到禁入交付物** ⇒ ★**这把 ISS-087 从"许可没定"升级成"许可没定 + 隔离没执行"** ★
  ★**SW-B4 保持 high 但逾期天数更新** ★: ★**逾期 47 天** (due 10-25 → 12-11) ⇒ ★**本周仍无进展·口径仍待老板拍** ★
  ★**SW-B1 / SW-B3 保持 high** ★: ★**口径已写死, 只差板端一个数** ⇒ ★**本周仍无进展 (板不可达)·但本周把 age 模型做成了可复算的真源** ★
"""
from __future__ import annotations

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FW_PATH = os.path.join(HERE, "frag_write.py")
spec = importlib.util.spec_from_file_location("frag_write_20261211_b", FW_PATH)
fw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fw)

AGENT = "sw-lead"

# ★**key = blocker id → (新 severity 或 None, 本周复核结论)** ★
# ★**desc 追加 ⇒ 老字一个不改 (★追加式·原文留在前面★)** ★
UPDATES = {
    # ---------------- 本周有实质进展 ----------------
    "SW-MODEL-B1": (
        "critical",
        " ★★【2026-12-11 周窗口复核 (sw-lead) · ★★严重性升级 high → critical·依据是本单亲手实测★★】★ "
        "★**本周用铁律三两通道验法实测出: 许可隔离【只在工具层生效】** ★ "
        "(★台账 SW/tools/model_asset_check.py 把 3 条 licensing-hold + 4 条 quarantined 判得清清楚楚 ⇒ 工具层这一侧是真有执行的★) "
        "⇒ ★**但 CLI/exec 层【一处拦截都没有】** ★ (★新闸 SW/tools/check_model_asset_isolation_bypass.py 实跑 rc=1·C2 红 7 处) ★ "
        "⇒ ★**四处直接引用禁入资产路径且含[能变成产物]的原语**: SW/tools/rknn_bench.py:124 · SW/tools/int8_chain.py:67 · "
        "SW/tools/iss263_extra_probe.py:8 · SW/tools/rk3572_model_rebuild.sh:64 ★ "
        "⇒ ★**--trace 字节级溯源 (本单亲手跑)**: 盘上 model_heads.onnx (sha256 adac68f8…) = cut_postprocessor.py 剪 yolov5n-sim.onnx 的产物 sha256 **逐字节相同** "
        "⇒ ⇒ ★**ISS-263 旗舰产物 (249,360 B · md5 97a34fff0b855b92681f26627dba5354) 的源头是 MOD-YOLOV5N-640-ARS45-REBUILD "
        "(state=licensing-hold ⇒ 禁入交付物)** ⇒ ★**那条被全项目当作[转换链已通]证据的产物, 源头是禁入的** ★ "
        "⇒ ★**所以这条不再只是[许可没定], 升级成[许可没定 + 隔离没在第二通道执行]** ★ "
        "⇒ ★**处置权在 main/老板 (许可买 or 换栈 = ISS-087 老问题)·sw-lead 只报不拍** ★ "
        "⇒ ★**已登记 needs_from `iss451_license_isolation_cli_bypass` (to=main·due=2026-12-18)** ★",
    ),
    "SW-B1": (
        None,
        " ★【2026-12-11 周窗口复核 (sw-lead)】★ 口径仍写死 (纯 NPU 耗时 vs SDK 总耗时【分开报】) ⇒ ★**板端那个数仍拿不到 (板不可达)·本周无进展** ★ "
        "⇒ ★**但本周把 age 模型从[文档里的表]做成了[可复算的真源脚本]**: SW/tools/sw_hard_metrics_report.py (★--selftest 16/16 rc=0·含值型护栏: 逐字复现已发布整机账 8/8 + demo 账 3/3★) "
        "⇒ ★**⇒ 端到端结论现在一条命令可复算, 不再靠人抄文档** ★ ⇒ ★**⇒ 板端一旦有那个数, 结论当场就能出** ★ "
        "⇒ ★**卡点不变: 卡【板不可达】(不卡外部回复)·板到手即跑 SW/tools/iss263_roundtrip_probe.py** ★",
    ),
    "SW-B4": (
        None,
        " ★【2026-12-11 周窗口复核 (sw-lead)】★ ★**逾期 47 天** (due 2026-10-25 → 2026-12-11) ⇒ ★**本周仍无进展·口径仍待老板拍** ★ "
        "⇒ ★**但本周把[同硬件两个口径]的数做实了 (★SW/tools/sw_hard_metrics_report.py 现算★)**: "
        "口径A 67.34ms ❌ / 口径B 59.04ms ✅ / 口径C 42.67ms ✅ (★口径A·模式B·age=2·RK3572+yolov5n@640★) "
        "⇒ ★**⇒ 一句话: 同一套硬件, 口径A 不过、口径C 过 ⇒ [端到端达标/不达标]确实只等 Q1 这一句** ★ "
        "⇒ ★**卡点不变: 卡【老板拍板】(q1_latency_scope / q17_display_fps 已挂)** ★ "
        "⇒ ★**外部对象: 老板 (经 main 转达·sw-lead 不外发)** ★",
    ),
    "SW-B3": (
        None,
        " ★【2026-12-11 周窗口复核 (sw-lead)】★ ★**仍 0 数据 · 本周无进展 (板不可达)** ★ "
        "⇒ ★**本周补了一条[跨档代价]的量化**: 若 RK3572 也强制 FP32 ⇒ S6 从 2.0ms 涨到 9.3ms ⇒ T_od 18.91→26.21ms ⇒ "
        "★**age 仍=2** (26.21 < 33.34) ⇒ ★**在 yolov5n@640 这一档上 FP32 不跳档 (差 7.30ms 被 16.67ms 的台阶吸收)** ★ "
        "⇒ ★**但在 yolov5s@640 那一档上 (T_od 31.69→38.99) ⇒ age 从 2 跳到 3 ⇒ 端到端 67.34→84.01ms** ★ "
        "⇒ ★**⇒ [INT8 直通] 这件事的价值是【方案相关】不是【全局】**: 对小模型档无关, 对 yolov5s@640 档值一整个帧周期 ★ "
        "⇒ ★**卡点不变: 卡【板不可达】** ★",
    ),
    "SW-B2": (
        None,
        " ★【2026-12-11 周窗口复核 (sw-lead)】★ ★**仍 0 数据 · 本周无进展** ★ "
        "⇒ ★**光机逐帧延迟仍无法软件打点 (★出光是物理过程·没有可打点的信号★)** ⇒ 仍需高速摄影/示波器 ⇒ "
        "★**老板器材清单 11-04 已收窄成只剩逻辑分析仪 ⇒ 但逻辑分析仪【测不了光机出光】(★它测的是电信号·不是光★)** ★ "
        "⇒ ★**⇒ 这一条卡得比上周记录的更死: 连器材方向都需要重新确认 (高速摄影 OR 示波器+光电探头) ⇒ 已并入 needs_from【待 main 重新确认器材口径】** ★ "
        "⇒ ★**卡点不变: 卡【老板器材】·外部对象 = 老板 (经 main 转达)** ★",
    ),
}

# ★**本周没有实质进展的 blocker ⇒ desc 追加一句"本周无进展 + 卡点不变" (★不许灌水★)** ★
NO_PROGRESS = {
    "SW-FW-B1": "6 条烧录失败注入用例 (FI-1~FI-6) 【一条没跑过】⇒ 卡【板不可达】· 本周无进展",
    "SW-FW-B2": "S2 救砖链路 板端从未实测 (★量产一票否决项★) ⇒ 卡【板不可达】· 本周无进展 (软件层先验 10/10 仍有效)",
    "SW-FW-B3": "rootfs 实际体积未知 ⇒ 容量测算仍全是区间估计 ⇒ 卡【板不可达】· 本周无进展",
    "SW-FW-B4": "S2 无板先验的 L2 层器材未定 ⇒ 卡【老板器材】· 本周无进展",
    "SW-MODEL-B2": "交付集里唯一的许可干净候选 (TF OD API SSD-MobileNetV2-FPNLite·Apache-2.0) NPU 可转换性仍 0 数据 ⇒ 卡【板不可达 + 原厂工具链】· 本周无进展",
    "SW-TIM-B1": "复位释放链的 9 颗器件 EN/SS/CT 脚在网表里 0 条 ⇒ 卡【hw-lead 改网表 + 原厂 PG 规格】· 本周无进展",
    "SW-TIM-B2": "网表里没有任何硬件断电通路 ⇒ 关机语义三条口径待重定义 ⇒ 卡【main 裁决】· 本周无进展",
    "SW-TIM-B3": "SoC 侧无 USB VBUS 连接 ⇒ S2 救砖链路成立性未验 ⇒ 卡【hw-lead 改网表 + 原厂】· 本周无进展",
    "SW-B14": "视涯 0.49\" SiOLED 的 DSI init code / 时序 / DSC / 单色全彩 未拿到 ⇒ 显示侧只能阶段1 ⇒ 卡【老板/原厂】· 本周无进展",
    "SW-B15": "RK3572 上 rknn-toolkit2 是否支持 + 板端 librknnrt 版本兼容 未核 ⇒ 本周已由 rknn3-toolkit 1.2.0 路线绕开大半 (转换链已通) ⇒ 剩【板端接受性】卡【板不可达】· 本周无进展",
}


def main() -> int:
    stats = {"updated": 0, "sev_changed": 0, "no_progress": 0}

    def mutate(d):
        bl = d.setdefault("blockers", [])
        by_id = {b.get("id"): b for b in bl}
        # ---- 本周有实质进展的 ----
        for bid, (new_sev, note) in UPDATES.items():
            b = by_id.get(bid)
            if b is None:
                print("  ⚠ blocker %s 不在盘上 ⇒ 跳过 (不新增·不删改别人的)" % bid)
                continue
            old_sev = b.get("severity")
            b["desc"] = str(b.get("desc") or "") + note
            if new_sev and new_sev != old_sev:
                b["severity"] = new_sev
                stats["sev_changed"] += 1
                print("  ★ severity %s: %s → %s" % (bid, old_sev, new_sev))
            b["waiting_since"] = b.get("waiting_since") or "2026-10-21"
            stats["updated"] += 1
        # ---- 本周无进展的: 追加一句 (★老字不动★) ----
        for bid, tail in NO_PROGRESS.items():
            b = by_id.get(bid)
            if b is None:
                continue
            b["desc"] = str(b.get("desc") or "") + (" ★【2026-12-11 周窗口复核 (sw-lead)】★ " + tail)
            stats["no_progress"] += 1
        d["updated_at"] = "2026-12-11"
        d["updated_by"] = "sw-lead"

    d = fw.update_fragment(AGENT, mutate)
    print("✅ blockers 已原子写回 (via frag_write.update_fragment)")
    print("   实质进展复核 %d 条 (其中 severity 变更 %d 条) · 无进展复核 %d 条 · blockers 总数 %d"
          % (stats["updated"], stats["sev_changed"], stats["no_progress"], len(d.get("blockers") or [])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
