# 共生岛 · 专项验收与整体互评

## 期末整体互评

2026-12-27，本组完成对 [ee65919](https://github.com/seobang564-web/gongshengdao/tree/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5) 的整体互评。19 项中 17 项通过，项目互评分 **90/100**。聊天写入确认和课表测试样本完整性各扣 5 分。本轮在该版本上重跑了待办重排三例，8 个检查点全部通过。

[整体互评报告](overall/README.md) · [19 项评分明细](overall/scores.json) · [复跑指南](overall/replay.md)

## 待办重排专项验收

[阅读报告](reschedule/results/report.md) · [逐项证据](reschedule/results/evidence-index.json) · [复跑服务层测试](reschedule/results/report.md#复跑方法)

**冻结版技术复跑结果（2026-12-21）**　三个公开场景的 8 个候选检查点均通过。确认前，已提交的日程保持不变。确认后，受影响的排程按建议调整。可用时间不足时，界面提示剩余缺口，未排完的工作仍保留。补充回归另计 12 项，均通过。

2026-12-22 归档的专项报告仅覆盖 `9d0b9e6` 的 [SPEC-SC-6](../docs/02_规约/验收规约.md#L40) 待办重排变更，专项结果不直接折算为项目分。

### 专项版本与分工

共生岛组实现功能，伙伴验收组「基于权限矩阵的 API 越权检测与回归测试系统」负责专项验收。兰冰安排并负责本次验收，AI 按安排执行自动化复跑、整理证据及起草报告。刘暄的复核范围限于专项报告、证据索引和未解决项。

| 用途 | 固定提交 |
| --- | --- |
| 变更前基线 | [1da7d031efbf069128f6910f1142f9b1835b28b3](https://github.com/seobang564-web/gongshengdao/commit/1da7d031efbf069128f6910f1142f9b1835b28b3) |
| 受验合并提交 | [9d0b9e69c919c35c7361c8668d79141feeed7087](https://github.com/seobang564-web/gongshengdao/commit/9d0b9e69c919c35c7361c8668d79141feeed7087) |
| 本组验收方案 | `b0d03358d48c06c2ad1a8c02bc927baaeb5626aa`，分支 `codex/gongshengdao-review` |

GSD-01 和 GSD-02 保留执行前的原文。「待执行」和清单中的空运行字段记录当时的状态。当前进展以本页为准。旧方案中的独立认定流程不再安排，后续文档提交不改变受验版本。

### 专项验收过程与证据入口

| 任务 | 工作与结果 | 依据 |
| --- | --- | --- |
| GSD-01 | 固定变更前后版本及本地标签 `acceptance/reschedule-spec-sc-6-v1` | [基线说明](baseline/baseline.md) · [版本清单](baseline/manifest.json) |
| GSD-02 | 按 v0.1 草案列出三个公开场景和 8 个候选检查点 | [验收方案](reschedule/acceptance-spec.md) · [用例表](reschedule/test-cases.md) |
| GSD-03 | 准备独立的 Windows x64 环境，核对工具链 | 环境记录单独保存 |
| GSD-04 | 本组复跑伙伴用例，基线回归 535/535、受验专项 29/29、受验回归 542/542 | [伙伴原始自测索引](../evidence/README.md#L44-L46)，[本组复跑统计](reschedule/results/suites.json) |
| GSD-05 | 独立核对服务层的建议、确认前状态和确认后结果 | [服务层判读](reschedule/results/service.json) |
| GSD-06 | 通过 Electron 桌面自动化核对提示及确认操作，与服务层共同覆盖上述 8 项 | [页面与状态对照](reschedule/results/desktop.json)，未计作人工试用 |
| GSD-07 | 补充回归 12/12，含 11 项新测和 1 项同版证据复核 | [补充回归明细](reschedule/results/supplement.json)，单独统计 |
| GSD-08 | 汇总专项报告、证据索引和待核事项 | 组内复核稿已整理 |
| GSD-09 | 整理公开报告、截图和复跑程序 | [报告及复跑说明](reschedule/results/report.md) · [证据索引](reschedule/results/evidence-index.json) |

## 适用范围

- 原始数据库、日志、保留用例和未发布的互评材料保存在仓库之外。
- 本组在[项目仓库](https://gitee.com/llan-bing/auth-matrix-generator)管理评价器、校准记录、D6 设计卡和 D7 签署与回应卡。
