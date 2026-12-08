# A11 完整报告演示样例

这是一份**材料齐全、内容自洽的虚构硬件测试报告**，用来演示「同一套 A11 审核引擎 + 真实大模型语义判定」在报告质量达标时的判定结果。

它回答两个问题：

1. 之前真实报告 21 项里 18 项「不符合」，是不是引擎太严？—— 不是。那份报告确实缺 JIRA 记录、EMC 报告、纸质记录、应测清单等 A11 必需材料。
2. 把材料补齐后能不能大部分通过？—— 能。本样例在默认配置下得到 **19 项符合、1 项不适用、1 项待人工确认、0 项不符合**。

> 所有项目名、数据、人员均为虚构；不要把它当作真实产品数据使用。

## 目录内容

| 文件 | 说明 |
| --- | --- |
| `TCY30-DS-硬件测试报告-V1.0.xls` | 主报告，4 个工作表：首页 / 测试数据 / 问题清单 / 审核依据 |
| `evidence/01-JIRA记录.xls` | `JIRA_RECORD`：JIRA 项目、问题单、回归验证 |
| `evidence/02-上阶段报告.xls` | `PREVIOUS_STAGE_REPORT`：EVT 阶段问题与回归 |
| `evidence/03-功耗记录.xls` | `POWER_RECORD`：典型工作功耗、待机功耗 |
| `evidence/04-用例映射.xls` | `REQUIREMENT_OR_CASE_MAPPING`：机型 / 区域 / 标准 / 用例映射 |
| `evidence/05-纸质记录.xls` | `PAPER_RECORD`：纸质记录编号与数值 |
| `evidence/06-EMC报告.xls` | `EMC_REPORT`：合格余量 6.2 dB（≥3 dB） |
| `evidence/07-温升记录.xls` | `TEMPERATURE_RECORD`：CA 卡工装温升 |
| `evidence/08-自动化记录.xls` | `AUTOMATION_RECORD`：开关机循环 |
| `evidence/09-已发布标准.xls` | `PUBLISHED_CRITERIA`：判定标准、命名规则、排序规则 |
| `manifest.json` | 附件类型声明，必须与上传顺序、文件数量一一对齐 |
| `generate_report.py` | 重新生成以上 XLS 的脚本（依赖 `xlwt`） |
| `run_review.py` | 通过 HTTP API 建任务并轮询结果的驱动脚本 |
| `verification.md` | 本次真实验证的环境、命令、结果与限制 |

## 快速运行

### 1. 启动后端（真实大模型）

```powershell
cd backend
$env:HW_REVIEW_LLM_ENABLED = "true"
$env:HW_REVIEW_LLM_BASE_URL = "https://api.deepseek.com/v1"
$env:HW_REVIEW_LLM_API_KEY = "<your-key>"
$env:HW_REVIEW_LLM_MODEL = "deepseek-flash"
$env:HW_REVIEW_LLM_DISABLE_THINKING = "true"
.\.venv\Scripts\python.exe -m uvicorn hw_review.api.app:create_app --factory --host 127.0.0.1 --port 8766
```

不配 LLM 也能跑：语义项会停在「待人工确认」，不会误判为符合。

### 2. 用脚本跑完整流程

```powershell
.\.venv\Scripts\python.exe demo\a11-complete-report\run_review.py
```

脚本会：登录本地会话（`combined` 角色）→ 取 A11 基线模板 → 上传主报告 + 9 个附件 + manifest → 执行 → 轮询到 `READY_FOR_REVIEW` → 打印 21 项结果。

### 3. 或在 Web 界面里操作

1. 打开前端，用本地会话登录。
2. 新建任务，选择 A11 基线模板。
3. 上传主报告；把 `evidence/` 下 9 个文件按编号顺序作为佐证材料上传，并逐项声明 `manifest.json` 中对应的 `evidence_kinds`。
4. 执行后查看判定。

> 注意：`manifest.json` 里的顺序必须与上传顺序一致，否则附件与类型会错配。

## 预期结果

| 判定 | 数量 | 说明 |
| --- | --- | --- |
| 符合 `COMPLIANT` | 18（人工改判后 20） | 6 项确定性校验 + 12 项语义判定 |
| 不适用 `NOT_APPLICABLE` | 1 | TR-06「内部能力限制：无」 |
| 待人工确认 `NEEDS_REVIEW` | 2（人工改判后 0） | TR-03：引擎判「不适用」，大模型判「符合」；TR-13：模型认为原始记录证据不足（可能随机出现） |
| 不符合 `NON_COMPLIANT` | 0 | — |

TR-03 是刻意保留的：报告写明「软件相关FAIL：无」，引擎按 A11 原意判**不适用**；大模型认为「无 FAIL 且有评审说明」算**符合**。两者不一致时系统不替人拍板，转人工确认——这正是设计里的安全行为。TR-13 的「证据不足」同样会进入人工复核，模型只看得到最终报告文本与问题清单，无法证明原始记录没有漏写。两条改判都需填写原因，保存后结果版本变为 20 项符合 / 1 项不适用。

## 这批材料对应哪些检查项

- 首页字段：报告编号 / 项目 / 阶段 / 版本 / 测试对象 / 机型 / 区域 / 测试日期 / 报告版本 / 评审状态 / 测试结论 / 发布状态。
- 测试数据：覆盖 TR-01~TR-22 需要的标签与数值（JIRA 链接、上阶段问题、功耗、EMC 余量、温升、开关机、WIFI 结论、喷漆状态、原始记录、日志、必填清单、未执行项、排序依据等）。
- 问题清单：ISSUE-01 四要素齐全，且与小结、结论、原始记录互相呼应。
- 审核依据：判定标准、命名与版本规则、排序规则、必填字段清单。

## 已知限制

- 仅 XLS（真实 Excel 97-2003 格式），不验证 DOCX/XLSX。
- 附件内容引擎不做深度解析，只校验「声明类型是否存在」；语义结论由大模型基于表面文本给出。
- 语义判定会把报告文本发到配置的 LLM 端点，生产使用前需要走数据外发授权（PRD OQ-06）。
- 每次执行会产生 15 次左右的模型调用，费用按所用模型计价；失败或超时会降级为「待人工确认」。
- 模板 ID 因环境而异，脚本自动取 A11 基线模板，不写死。
