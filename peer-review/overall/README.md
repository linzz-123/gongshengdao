# 共生岛整体互评报告

**项目互评分 90/100**　19 项中 17 项通过。待办重排三例的 8 个检查点全部通过。聊天写入确认、课表测试样本完整性各扣 5 分。

受评版本为 [ee65919](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/README.md)，基线为 [9d0b9e6](../baseline/baseline.md)。2026-12-26 冻结本组契约 `25b7c5ce7e97`，12 月 27 日完成评分。兰冰负责并确认结论，授权公开。Codex 执行自动化测试、核对证据并整理报告。互评分供课程复核，课程成绩由教师核定。

[复跑指南](replay.md) · [评分明细 JSON](scores.json) · [自动化测试及安装记录摘要](evidence/verification.json) · [重排结果](evidence/sc6.json) · [课表对照](evidence/ocr.json)

## 测试范围

- Windows 11 版本 26300，Node.js 24.17.0、npm 11.13.0、Python 3.13、OpenCV 4.14.0。类型检查通过。主批次 62 个测试文件共 1,196 项，1,192 项通过、4 项跳过、0 项失败。
- 另行执行跳过项中的两项本地记忆模型测试和一项合成课表测试。真实数据集为空，相应入口提前返回，未计作真实样本验证。补跑与主批次分别统计。
- 采用[原三例](../reschedule/test-cases.md)及同版测试。服务层使用合成数据、独立 SQLite 文件和固定时间。聊天故障通过本机模拟服务复现。界面结论依据组件与实际输出对照。
- 对照伙伴的[验收规约](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/docs/02_规约/验收规约.md)及 [ADR-011](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/docs/03_ADR/ADR-011_验收范围调整.md)，本轮按下表 19 项判据计分。每项通过得满分，存在反例该项得 0 分，同一问题仅计一次。

## 七维度得分

| 功能完整性 | 正确性与稳定性 | 对抗需求 | 工程质量 | 测试与证据 | 用户体验 | 文档与交付 |
| --- | --- | --- | --- | --- | --- | --- |
| 20/25 | 20/20 | 20/20 | 10/10 | 5/10 | 10/10 | 5/5 |

## 两项改进建议

### M3B-01　聊天写入时机与说明有差异

[README 第 62 行](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/README.md#L62)将改动类操作描述为统一出确认卡片。按本组 F04 冻结条件，涉及日程写入时应先确认。复跑[聊天工具测试](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/tests/chat-tools.test.ts#L187-L216)，无冲突例会直接产生一行记录，返回结果卡，撤销后为零行。新增任务也直接产生任务与时间块。冲突班会则会等用户确认后再写入。

建议明确哪些动作允许直接保存后撤销，哪些必须先确认。若所有写入都要求事前确认，请同步调整行为和测试。该反例只适用于 F04 的确认时机。伙伴 SPEC-AI-1 考查工具调用的正确性，两者分开评价。

### M3B-02　课表测试漏掉整类样本仍报告通过

同一种子生成的 24 份标注摘要相同。纯英文目录生成 24 张图，两轮识别一致，字段准确率 96.22%。含中文的临时目录缺少全部 6 张拍照样本，测试命令仍返回成功，报告 117 项通过。实际样本数为 18。该差异发生在样本生成和计数环节，不能据此推断实际照片的识别能力。

[生成脚本](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/services/ocr/tools/make_synthetic.py#L314)调用 JPEG 写入后没有核对返回值。[统计测试](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/tests/import-accuracy.test.ts#L125-L144)仅统计目录中找到的图片。建议检查写入结果，逐一匹配标注与图片，断言 4 类各 6 张。真实数据缺失时应显示跳过。

## 逐项评分

| 验收条件 | 得分 | 核查依据 |
| --- | ---: | --- |
| [F01 待办创建与完成](evidence/verification.json) | 8/8 | 第 8 周周四 15:58 录入 120 分钟实验报告，生成 16:10 和 19:30 两段。勾选及进度反馈后，21:41 回读剩余 0 分钟，状态 done。 |
| [F02 进度回读与验收记录导出](evidence/verification.json) | 7/7 | 回读时段、剩余分钟和完成状态。release.test.ts 的验收记录导出、数据范围和识别服务出错后继续写入均通过。 |
| [F03 课表导入、调课与撤销](evidence/verification.json) | 5/5 | 周次解析、调课和撤销通过。低置信度、无效周次与重叠各两项，共六条进入核对。24 张合成图在英文临时路径下均进入核对。 |
| [F04 聊天写入前确认及离线回退](evidence/verification.json) | 0/5 | M3B-01。冲突班会会先确认，但新增高数作业和无冲突社团例会在收到结果卡前已写入。两家模型都不可用时提示离线，仍能保存任务并勾选。 |
| [R01 排程确定性与时长约束](evidence/verification.json) | 7/7 | 200 组固定种子全部通过。重跑差异、打乱顺序差异、重叠、分段规则违反均为 0。79 项未完成作业全部提示风险。 |
| [R02 边界输入和时间缺口](evidence/verification.json) | 5/5 | 超出第 20 周和结束早于开始等输入被拒绝。晚自习占用后实验报告仍缺 60 分钟，未超排。 |
| [R03 持久化](evidence/sc6.json) | 4/4 | 三例均关闭并重新打开 SQLite，同版迁移后 17 张表的业务列和行与关闭前相同。范围为数据库重开。 |
| [R04 建议失效后的恢复](evidence/verification.json) | 4/4 | 18:00 出方案到 19:01 再确认返回 expired。把报告改成 150 分钟后，旧建议返回 stale 和新方案，确认新方案后才生效。 |
| [C01 三种重排场景](evidence/sc6.json) | 7/7 | 班会后报告改至 20:10。招新后作业第二段 10:10、背单词 11:10 开始。晚自习挤占后卡片显示缺 1 小时，写入后风险一致。 |
| [C02 确认前状态](evidence/sc6.json) | 5/5 | 三例建议前后用独立只读连接核对 17 张表，差异为空。确认时只改活动与时间块两表。放弃方案后不写入，原方案失效。 |
| [C03 原有流程回归](evidence/sc6.json) | 8/8 | 旧版 8 个文件内的 361 项用例都能按文件名、完整名称和状态在新版对应。三例的时段、风险及活动一致，重排前后无表变化。 |
| [E01 模块依赖](evidence/verification.json) | 5/5 | 共享排程模块的导入中未见窗口或主进程存储依赖。渲染页经 window.gsd.invoke 和预加载层转发。两个 TypeScript 项目的类型检查通过。 |
| [E02 错误传递](evidence/verification.json) | 5/5 | 模拟主服务返回 500 时切换备用服务。双方都失败时返回 unreachable，可区分服务不可用和日程处理失败。 |
| [T01 正反例覆盖](evidence/verification.json) | 5/5 | 测试覆盖新建、无效输入、放弃、过期、变更后再确认与跨午夜。旧流程用例保留，另有原始三例对照。 |
| [T02 证据复跑](evidence/ocr.json) | 0/5 | M3B-02。相同种子产生 24 份真值。含中文的临时目录丢失全部 6 张拍照样本，测试仍报通过。只在本项记录漏测。 |
| [U01 调整反馈](evidence/sc6.json) | 5/5 | 重排组件分别绑定原安排、新活动与建议，并显示风险说明。时间不足时卡片和确认后的风险均提示 60 分钟缺口。核查覆盖视图绑定与服务实值。 |
| [U02 纠错入口](evidence/verification.json) | 5/5 | 核对页可定位下一个待处理项并显示原因。6 条问题全部处理前禁用保存，修正后待处理数降至 0 并可保存。 |
| [D01 安装与首次启动](evidence/verification.json) | 3/3 | 采纳 1754 包的安装记录、19 项启动检查及后续修复版的解压运行记录。评分范围详见下文。 |
| [D02 版本与范围](evidence/verification.json) | 2/2 | 包清单为 0.1.0，安装记录同名。构建说明注明 Node 24、Python 3.13、未签名及视频另配。ADR-011 将桌面验收范围限定到 Windows 11 24H2。 |

## D01 给分依据

兰冰确认 D01 按既有交付证据给 3 分。[12 月 16 日的安装记录](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/evidence/release/windows_20261216_install/README.md)对应 1754 包，安装成功且启动检查 19/19。[后续修复记录](https://github.com/seobang564-web/gongshengdao/blob/ee65919f07dcbbb4cd9872fa33b75d48f11a5da5/evidence/release/windows_20261221_explorer_fix/资源管理器修复复测报告.md)使用 win-unpacked。两者共同作为交付流程的评分依据。本轮未对 ee65919 对应的独立安装包另做安装测试。
