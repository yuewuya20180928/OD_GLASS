# PROGRESS_SNAPSHOT.md —— 进展快照 (自动生成 2026-12-04 15:33)

> ★**这是 token 断电前的续传凭据**。会话被掐断后: 先读本文件 + `TASK_BOARD.md`, 再继续干活。
> ★本文件由 `state/gen_progress_snapshot.py` 生成, **数字全部实时读, 不写死**。

## 一、当前状态

- 阶段门: <Command './status.sh 2>/dev/null | sed -n '4p'' timed out after 120 seconds>
- 交付质量门: <Command 'python3 state/gate_check.py 2>/dev/null | grep -E 'Q1' | head -1' timed out after 120 seconds>
- 门禁: merge rc=0 · issue rc=1
- 问题单: 共 443 条 · closed=101 · deferred=15 · fixed=5 · fixing=1 · open=12 · verified=309
- GitHub 上次推送: 2026-12-04T12:07:09+08:00

## 二、执行中 (谁在干什么)

- **ISS-449** · main · 「板那一趟」本体 · ★★重出 + 补真差异 + 布局 + 布线 45→0 + Gerber/投产包·同一趟做完★★ · 派出于 ?

## 三、待办

### 3.1 等老板拍板 (外部依赖, 不算总工失职)

- ISS-041 · ★★[当前 demo 板] 测试条件缺失 ⇒ G3 那一关不可判通过 (★2026-11-04 09:57 起: 不含热电偶/假皮肤, 老板已定 demo 
- ISS-116 · ★★工作方式改造: 老板任务先落 GitHub 总表 + token 守护 (老板 10-29 09:59 亲自要求)

### 3.2 等我做 (项目总工)

- ISS-109 · ★R-GEO 六问全 0 答复: ISP 吞吐余量 1.9% vs 50.7% 完全相反 (一票否决级) + 采集链/散热结论都不能定版
- ISS-125 · ★R-GEO 六问的其余五问要按 RK3576 口径重写问询 (问 01/02/04/05/06 仍是 0 答复)
- ISS-126 · ★★板厚档位未定 ⇒ 检修口净空只有 4.90 那一档过 (1.22mm 档净空 4.48 破 4.50 硬要求)
- ISS-128 · ★★主控换 RK3572 ⇒ 板面积账 + 逃线层数全部重算 (封装 FCCSP550L 14.3×15.5mm / 550 球, 比 RK3576 小)
- ISS-129 · ★★★RK3572 (4 TOPS) 板端纯 NPU 实测 ⇒ 端到端 60ms 硬指标生死判定 (★T2 翻案条件推算已命中)
- ISS-130 · ★★★RK3572 功耗 670mW (原厂口径) vs 贴皮肤 43°C 红线 —— 从「待定」变「可判」
- ISS-133 · ★★★显示架构变更: '屏' ≠ '光机' ⇒ 必须新增一级耦合光学 ⇒ 镜框光学腔体/分光器/整机空间全部重算
- ISS-155 · ★★★★[demo 头号卡点] rk3572 不是 rknn-toolkit2 合法 target ⇒ 用 rk3576 target 转的 .rknn 能
- ISS-156 · ★★[demo 供应链] 自研主板的三件前置选型: camera 模组 / 屏模组 / RK3572 核心板 (★主板的 FPC 座由模组倒逼)
- ISS-160 · ★★★[自己画图] demo 主板图纸链: KiCad 10 工具链(免 root AppImage) + 参数化生成器 + DRC 门禁(已 rc=0) 
- ISS-169 · ★★[demo 板可制造性] demo 主板的边界已定 (Type-C 供电 · 不装电池 · 板上只有这一块) + SoM 座的 pin1 排向待查证 +
- ISS-449 · 「板那一趟」本体 · ★★重出 + 补真差异 + 布局 + 布线 45→0 + Gerber/投产包·同一趟做完★★

### 3.3 三个总工可自行推进 (队列 cron 每 30 分钟自动派)

- (无)

## 四、恢复步骤 (token 恢复后照此走)

1. `cd projects/smart_glasses && git pull` (或读本文件 + TASK_BOARD.md)
2. 读 `TASK_BOARD.md` §1 (老板最新任务) / §2 (执行中) / §3 (待办)
3. 读本文件 §2 / §3 确认最新状态
4. **先落盘再干活**: 新任务先登记到 `TASK_BOARD.md` + `state/issue_log.yaml`, 再动手

## 五、阶段门原始输出

```
{
  "current_gate": "G1",
  "passed_gates": [
    "G0"
  ],
  "g1a": {
    "passed": false,
    "red": 1,
    "criteria": [
      {
        "id": "G1a-1",
        "name": "ERC = 0 (KiCad 自己跑 ERC)",
        "desc": "原理图电气规则零违规",
        "ok": true,
        "detail": "rc=0 (python3 state/check_sch_erc.py)"
      },
      {
        "id": "G1a-2",
        "name": "图上脚数 == 表里脚数 (K=0)",
        "desc": "逐器件点名, 少画一根脚都不许过",
        "ok": true,
        "detail": "rc=0 (python3 state/check_sch_pinfull.py)"
      },
      {
        "id
```
