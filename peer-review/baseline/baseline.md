# GSD-01 · SPEC-SC-6 受验身份

[返回专项入口](../README.md) · [版本清单](manifest.json) · [验收方案](../reschedule/acceptance-spec.md)

2026-12-21 核对。本组在 [Fork](https://github.com/linzz-123/gongshengdao) 的 `codex/gongshengdao-review` 上保留专项材料。[原始仓库](https://github.com/seobang564-web/gongshengdao) 为 upstream，已禁用向其推送。冻结依据为本组对历史提交的选择，标签仅保留在本地。

| 用途 | 完整提交 SHA | 可核查事实 |
| --- | --- | --- |
| 变更前基线 | `1da7d031efbf069128f6910f1142f9b1835b28b3` | 今日待办已合入，SPEC-SC-6 已列出但尚未标记完成 |
| 功能实现 | `dee4b751537abe4bd6ab87edc5816d34f4b8ca9c` | 新增临时活动、试算、确认、钉住与专项测试 |
| 专项受验 | `9d0b9e69c919c35c7361c8668d79141feeed7087` | 2026-12-02 合并功能分支，第一、第二父提交依次为上述两版 |

受验版与实现版的文件树均为 `61447fe76f2bf1131bea3a3c1a6e3b21db8a66d0`。相对基线共 47 个文件变化，新增 3,178 行、删除 105 行。关键差异涉及 [006 迁移](../../app/main/db/migrations/006_reschedule.sql)、[重排服务](../../app/main/reschedule.ts)、[差异计算](../../app/shared/reschedule/index.ts)和[用户确认流程](../../app/renderer/src/reschedule.ts)。两版依赖锁文件对应同一 Git 对象。

## 复核方法

在仓库根目录执行以下只读检查。若本地标签缺失，先使用清单完整 SHA 核对，记录标签缺失，禁止用最新 main 替代。

```powershell
git rev-parse 'acceptance/reschedule-spec-sc-6-v1^{commit}'
git show -s --format='%H %T %P' 9d0b9e69c919c35c7361c8668d79141feeed7087
git rev-parse 'dee4b751537abe4bd6ab87edc5816d34f4b8ca9c^{tree}'
git diff --shortstat 1da7d031efbf069128f6910f1142f9b1835b28b3 9d0b9e69c919c35c7361c8668d79141feeed7087
```

标签解析结果必须等于受验 SHA。后续我方文档或测试提交单独登记，不能用分支 HEAD 自动填写目标版本。清单中的 `target_blobs` 是受验提交内的 Git blob ID，按 `git rev-parse <提交>:<路径>` 核对。它们只校验材料内容，无法证明生成环境或审批。空值表示尚未取得相应记录，后续运行用独立清单引用本版。

## 来源与限制

- 对比[基线规约](https://github.com/seobang564-web/gongshengdao/blob/1da7d031efbf069128f6910f1142f9b1835b28b3/docs/02_%E8%A7%84%E7%BA%A6/%E9%AA%8C%E6%94%B6%E8%A7%84%E7%BA%A6.md#L40)和[受验规约](https://github.com/seobang564-web/gongshengdao/blob/9d0b9e69c919c35c7361c8668d79141feeed7087/docs/02_%E8%A7%84%E7%BA%A6/%E9%AA%8C%E6%94%B6%E8%A7%84%E7%BA%A6.md#L40)，二者均列明三个插入场景。对方已实现双方约定的专项功能。本组仍须核实提案来源、实际日期、教师批准范围和双方对版本的确认，分别记录技术结果与 E2 认定。
- [公开场景记录](../../evidence/reschedule_confirm/spec_sc_6.json)含 7 条记录，其中 4 条有显式 check 字段。[Vitest 文本](../../evidence/reschedule_confirm/vitest_darwin.txt)记载 2 个文件、29 项通过。[冒烟 JSON](../../evidence/reschedule_confirm/smoke_darwin.json)含 10 项检查，其中 reschedule 是一条页面路径。以上均由共生岛组提供，当前仅静态核查。
- [服务测试](../../tests/reschedule-service.test.ts)在收尾时写入固定的 passed 标记，后续必须结合测试进程退出码和逐项断言核对。对方快照选择 7 张日程相关表，稳定性比较覆盖任务、日期和起止时间，不能据此推断全部表和全部字段均已验证。
