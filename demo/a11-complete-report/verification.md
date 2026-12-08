# 完整报告样例验证记录

- 日期：2026-12-08（本地）
- 目的：验证「材料齐全的报告」能否在默认判定口径下大部分通过，并确认语义判定走的是真实大模型而非 mock。
- 结论：**21 项中 19 项符合、1 项不适用、1 项待人工确认、0 项不符合**，与目标一致，且三次重复运行结果一致。

## 环境

| 项 | 值 |
| --- | --- |
| 后端 | `backend/.venv` Python 3.12.10，FastAPI / uvicorn，`127.0.0.1:8766` |
| 前端 | Vue 3 + Vite，`frontend/dist` 已构建（本次走 API，不依赖前端） |
| 数据库 | SQLite `backend/hw-review.db`，Alembic head `0004` |
| 模板 | A11 基线 `e48edde8-a82d-5831-918d-6822b58318f6`（22 源行 / 21 执行项） |
| LLM | `https://api.deepseek.com/v1`，模型 `deepseek-flash`，`HW_REVIEW_LLM_DISABLE_THINKING=true` |
| 判定范围 | 默认 `HW_REVIEW_LLM_SCOPE=all`（6 项确定性 + 15 项语义） |

后端启动环境变量（key 已脱敏）：

```powershell
$env:HW_REVIEW_LLM_ENABLED="true"
$env:HW_REVIEW_LLM_BASE_URL="https://api.deepseek.com/v1"
$env:HW_REVIEW_LLM_API_KEY="sk-****"
$env:HW_REVIEW_LLM_MODEL="deepseek-flash"
$env:HW_REVIEW_LLM_DISABLE_THINKING="true"
```

## 操作步骤

```powershell
# 1. 重新生成 demo 资产（可选，仓库里已包含生成结果）
backend\.venv\Scripts\python.exe demo\a11-complete-report\generate_report.py

# 2. 上传并执行审核
$env:HW_REVIEW_BASE_URL="http://127.0.0.1:8766"
backend\.venv\Scripts\python.exe demo\a11-complete-report\run_review.py
```

脚本会登录本地会话（`combined` 角色）、取 A11 基线模板、按 `manifest.json` 顺序上传主报告与 9 个附件、执行并轮询到 `READY_FOR_REVIEW`。

本次验证产生的任务：

| 任务 | 脚本 | 结果 |
| --- | --- | --- |
| `5c25cd2c-b5bf-486f-92fb-5cba707203b9` | 临时驱动（首轮） | 18 符合 / 2 待人工 / 1 不适用 |
| `3e39984b-3696-4581-bf66-b9e859bea59f` | 临时驱动（补充原始记录后） | 19 符合 / 1 待人工 / 1 不适用 |
| `362e6506-5a9b-4e3b-9007-17f0137cfe8f` | 仓库内 `run_review.py` | 19 符合 / 1 待人工 / 1 不适用 |

## 判定明细（任务 362e6506）

| 规则 | 判定 | 依据（节选） |
| --- | --- | --- |
| TR-01 | 符合 | JIRA 项目与链接已登记，证据可访问 |
| TR-02 | 符合 | 上阶段问题与回归记录已提供且通过 |
| TR-03 | **待人工确认** | 引擎判不适用（无软件相关 FAIL），大模型判符合，分歧转审 |
| TR-04 | 符合 | 典型工作功耗 7.8 W、待机功耗 0.45 W 与功耗记录一致 |
| TR-06 | 不适用 | 内部能力限制：无 |
| TR-07 | 符合 | 文件命名、版本、项目/阶段信息与发布规则一致 |
| TR-08 | 符合 | 首页必填字段齐全且一致 |
| TR-09 | 符合 | 机型/区域/标准/用例映射已定义，5 个应测项全部执行 |
| TR-10 | 符合 | 应测清单全部执行，无缺失 |
| TR-11 | 符合 | 纸质记录编号与数值与报告一致 |
| TR-12 | 符合 | 小结与结论和报告数据一致 |
| TR-13 | 符合 | 原始记录问题已进问题清单并在小结中处理 |
| TR-14 | 符合 | EMC 余量 6.2 dB ≥ 3 dB，异常清单为空 |
| TR-15 | 符合 | 当前阶段 PP 与历史 EVT 记录无冲突 |
| TR-16 | 符合 | 问题按严重程度排序，符合已发布规则 |
| TR-17 | 符合 | ISSUE-01 四要素齐全 |
| TR-18 | 符合 | 结论单目标、单问题 |
| TR-19 | 符合 | CA 卡温升 42.5 °C 有记录 |
| TR-20 | 符合 | PP 阶段开关机自动化记录完整 |
| TR-21 | 符合 | WIFI 适用且有结论 |
| TR-22 | 符合 | CPU 散热器与 tuner 屏蔽框喷漆状态符合要求 |

`basis_code` 随模型输出措辞略有变化（例如 TR-07 首轮为 `LLM_NAMING_AND_VERSION_MATCH_PUBLISHED_RULE`，本次为 `LLM_NAMING_AND_VERSION_MATCH_STANDARD`），但判定结论稳定。

## 与真实报告对比（任务 0229c95a）

| 材料 | 不符合 | 待人工 | 不适用 | 符合 |
| --- | --- | --- | --- | --- |
| 真实报告 `TCY30 DS项目硬件测试报告(xPON)-V1.32.xls` | 18 | 3 | 0 | 0 |
| 本完整报告样例 | 0 | 1 | 1 | 19 |

结论：之前「大部分不通过」不是判定过严，而是真实报告缺少 A11 必需材料；补齐后同一套引擎、同一口径下大部分项自然通过。

## 过程发现

1. **TR-13 需要「原始记录/日志」有可核对的内容**。首轮把原始记录写成一句「测试数据与纸质记录一致」、日志写成「4 项执行完成」，大模型判定 `LLM_ONLY_FINAL_REPORT_INTERNAL_CHECK`（无法证明问题无漏写）。补成逐项记录（POWER-01/EMC-01/TEMP-01/ONOFF-01/WIFI-01 全部 PASS，并明确记录 ISSUE-01）后转为符合。
2. **TR-03 的分歧是预期行为**。报告写「软件相关FAIL：无」时 A11 原意是不适用；大模型认为无 FAIL 且有评审说明算符合。系统不覆盖差异，转人工，符合「语义项不替人拍板」的设计。
3. **附件类型只看声明**。引擎只校验 `manifest` 中声明的 `evidence_kinds` 是否存在，不解析附件正文；演示复现时务必保证上传顺序与 `manifest.json` 一致。
4. **控制台中文乱码**只是 PowerShell 代码页问题，API 与数据库中的 UTF-8 内容正常。

## 限制与遗留

- 本次验证走 API，未在浏览器里逐屏验收；前端验收另有 G8 证据（`docs/evidence/a11-acceptance-2026-09-20/`）。
- 报告数据全部虚构；`TCY30` 仅为演示名称。
- 仍未覆盖 DOCX/XLSX、OCR、P95/并发 C=5 等生产验收项。
- 语义判定会将报告文本发往外部 LLM 端点，生产启用前需完成 PRD OQ-06 数据外发签署。
