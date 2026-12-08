# 演示材料

本目录放的是可直接用于汇报的演示材料，全部基于仓库里的虚构示例报告，不含真实产品数据。

| 文件 | 说明 |
| --- | --- |
| `硬件测试报告审核智能体-演示.pptx` | 12 页演示幻灯片：背景、产品边界、架构、创建任务、自动执行、审核结果、人工复核、完成导出、验证与限制 |
| `演示视频.mp4` | 约 1 分 33 秒的全流程录屏，1920×1080 / 30fps，中文配音；流程与 PPT 第 5–11 页一致 |
| `a11-complete-report/` | 示例报告、9 份外部证据、manifest、生成/运行脚本与验证记录 |

## 复现录屏里的流程

```powershell
cd backend
$env:HW_REVIEW_LLM_ENABLED = "true"
$env:HW_REVIEW_LLM_BASE_URL = "https://api.deepseek.com/v1"
$env:HW_REVIEW_LLM_API_KEY = "<your-key>"
$env:HW_REVIEW_LLM_MODEL = "deepseek-flash"
$env:HW_REVIEW_LLM_DISABLE_THINKING = "true"
.\.venv\Scripts\python.exe -m uvicorn hw_review.api.app:create_app --factory --host 127.0.0.1 --port 8766
```

浏览器打开 `http://127.0.0.1:8766`，选择「组合角色」，按 `a11-complete-report/README.md` 的步骤上传主报告与 9 份证据即可。

## 录屏对应的任务

- 任务 ID：`bf665d4d-00b5-4581-bfcc-41b2022f8922`（本地数据库）
- 初次结果：18 项符合、1 项不适用、2 项待人工确认、0 项不符合
- 两条人工改判（TR-03 规则/模型分歧、TR-13 证据不足）后：20 项符合、1 项不适用、0 项待人工

> 演示数据均为虚构；语义判定会调用配置的 LLM 端点，使用时请遵守公司的数据外发要求（PRD OQ-06）。
