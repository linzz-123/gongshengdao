# 复跑共生岛整体互评

[返回报告](README.md) · [早期验收方案](../reschedule/acceptance-spec.md)

在独立目录检出共生岛 `ee65919f07dcbbb4cd9872fa33b75d48f11a5da5`。本页的测试脚本位于评价方 Fork 的 `peer-review/overall/tests`。Fork 旧专项的应用代码对应另一版本，请使用受评提交运行测试。

## 环境与主批次

使用 Windows 11、Node 24、npm 11 和 Python 3.13。在受评副本根目录执行以下命令。测试数据为项目公开夹具，临时结果保存在新目录。OCR 与记忆测试另需本地依赖。

```powershell
npm.cmd ci --ignore-scripts --no-audit --no-fund --include=dev
python -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r services/ocr/requirements.txt
$env:TZ = 'Asia/Shanghai'
$env:CI = '1'
$run = New-Item -ItemType Directory -Path (Join-Path (Get-Location) ('review-' + [guid]::NewGuid().ToString('N')))
$env:GSD_IMPORT_DATASET = Join-Path $run 'empty-dataset'
$env:GSD_EVIDENCE_DIR = Join-Path $run 'observed'
npm.cmd run typecheck
npm.cmd test -- --maxWorkers=3 --reporter=json "--outputFile=$run/tests.json"
```

主批次跳过项的处理方法如下。

- 按项目说明准备本地 bge-small-zh-v1.5 模型，固定 Xenova 版本 `75c43b069aac4d136ba6bc1122f995fedcfd2781`，再单跑 `tests/memory-spec.test.ts`。4 项中 2 项与主批次重叠。
- 课表测试见下文。真实集保持空目录，记录入口是否提前返回，不能将该返回算作图片已验证。

## SC-6 与数据重开

将本页目录中的 `tests/sc6.test.ts` 复制到受评副本的 `m3b/sc6.test.ts`，将 `tests/m3b.config.mts` 复制到受评副本根目录。将 `tests/judge.py` 放在刚才创建的 `$run` 目录。每次启动需创建新的复跑目录。

```powershell
$env:GSD_EVIDENCE_DIR = (New-Item -ItemType Directory -Path (Join-Path $run 'evidence')).FullName
$env:GSD_USER_DATA = (New-Item -ItemType Directory -Path (Join-Path $run 'data')).FullName
& ./node_modules/.bin/vitest.cmd run -c m3b.config.mts --maxWorkers=1
if ($LASTEXITCODE -ne 0) { throw '三例采集失败' }
Push-Location $run
try {
    python -B judge.py
    if ($LASTEXITCODE -ne 0) { throw '检查点存在差异' }
} finally {
    Pop-Location
}
```

核对 `assessment.json` 与[本次结果](evidence/sc6.json)中的 status、points、diff。T0 为建议前，T1 为建议生成后，T2 为确认后，T3 为再次排程后。三个 restart 文件另行核对数据库重开。原 11 张表增至 17 张，8 个业务检查点保持一致。

在原基线 `9d0b9e6` 的独立副本运行旧的[专项脚本](../reschedule/results/replay.py)，使用对应锁文件。共同回归范围为 tests 下的 override-apply、override-db、todo-service、todo-state、todo-offline、schedule-plan、schedule-property、reschedule-service 八份 .test.ts 文件。按文件名、测试全名、状态和重复次数比对两版 JSON 结果。

## M3B-01 与 M3B-02

1. 单跑 `tests/chat-tools.test.ts` 与 `tests/chat-tools-service.test.ts`。核对新增任务、无冲突活动与冲突活动在返回卡片之前的状态，以及确认、撤销后的结果。
2. 从受评副本根目录使用其虚拟环境运行本页的 [probe.py](tests/probe.py)。将 TEMP 和 TMP 指向同一个纯英文临时目录，脚本会在其下创建英文和中文两个子目录。原版漏图时脚本输出样本数并以非零状态退出。修复后两组应各有 24 张图片，标注一一对应。
3. 在新的受评副本把 TEMP 和 TMP 指向含中文的可写目录，执行 `npm.cmd run evidence:import`。该命令会写入副本的 `evidence/timetable_import/`。核对 accuracy_synthetic.json、determinism.json、accuracy_real.json 与命令输出。
4. 使用纯英文临时目录，设置 `GSD_IMPORT_ACCURACY=1` 和新建的 `GSD_EVIDENCE_DIR`，单跑 `tests/import-accuracy.test.ts -t "合成集 24 张"`。对照[成对结果](evidence/ocr.json)，检查实际处理张数及确定性。
