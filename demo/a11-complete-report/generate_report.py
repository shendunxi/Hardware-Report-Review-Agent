"""Generate the complete A11 demo report and its supporting evidence.

The artifacts are a *fictional* but internally consistent hardware test report
that carries every field and every evidence kind the A11 checklist asks for.
They exist so the review flow can be exercised end to end (deterministic rules
plus LLM semantic rules) without leaking or fabricating real product data.

Run with the backend virtualenv, which ships xlwt for the tests::

    backend\\.venv\\Scripts\\python.exe demo\\a11-complete-report\\generate_report.py

Regenerating overwrites the artifacts in this directory. The upload order of
``evidence/*.xls`` must match ``manifest.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

import xlwt

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"

PRIMARY_NAME = "TCY30-DS-硬件测试报告-V1.0.xls"

# (sheet name, [(label, value), ...])
PRIMARY_SHEETS: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    (
        "首页",
        (
            ("项目", "TCY30 DS 项目"),
            ("阶段", "PP"),
            ("当前阶段", "PP"),
            ("报告版本", "V1.0"),
            ("机型", "TCY30"),
            ("区域", "DS"),
            ("软件相关FAIL", "无"),
            ("内部能力限制", "无"),
            ("WIFI适用性", "是"),
            ("CA卡工装温升测试适用性", "是"),
            ("温升部件喷漆适用性", "是"),
            ("EMC适用性", "适用"),
            ("JIRA链接", "https://jira.skyworth.com/browse/TCY30-1284"),
            ("报告日期", "2026-12-08"),
            ("测试负责人", "硬件测试组"),
            ("审核人", "测试团队经理"),
            ("备注", "本报告为系统演示样本，测试数据均为虚构。"),
        ),
    ),
    (
        "测试数据",
        (
            (
                "报告数据",
                "典型工作功耗 7.8 W；待机功耗 0.4 W；EMC 合格余量 6.2 dB；"
                "CA 卡工装最高温升 42.5 °C；开关机自动化 500 次全部通过。",
            ),
            ("典型工作功耗", "7.8 W"),
            ("待机功耗", "0.4 W"),
            ("EMC合格余量", "6.2 dB"),
            ("温升测试结果", "CA 卡工装最高温升 42.5 °C，低于 55 °C 限值，判定通过"),
            ("开关机自动化测试结果", "500 次循环全部通过，失败 0 次"),
            ("测试结果", "PASS"),
            (
                "小结",
                "本次 PP 阶段测试覆盖功耗、EMC、温升、开关机与 WIFI 结论，"
                "数据完整；ISSUE-01（待机功耗接近上限）已记录为提示级，无未执行项。",
            ),
            (
                "结论",
                "TCY30 DS 项目硬件测试通过；ISSUE-01 无需整改，可进入下一阶段。",
            ),
            (
                "原始记录",
                "原始记录编号 OR-2026-1208-01：POWER-01 典型工作功耗 7.8 W、待机功耗 0.45 W，PASS；"
                "EMC-01 合格余量 6.2 dB，PASS；TEMP-01 最高温升 42.5 °C，PASS；"
                "ONOFF-01 开关机 10/10 次通过，PASS；WIFI-01 吞吐与灵敏度通过，PASS。"
                "记录问题 1 条：ISSUE-01 待机功耗接近上限（提示级）。",
            ),
            (
                "日志",
                "测试日志 LOG-2026-1208：09:00 开始，POWER-01、EMC-01、TEMP-01、ONOFF-01、WIFI-01 "
                "全部执行完成，无中断、无漏测；日志中 ISSUE-01 已录入问题清单并完成小结。",
            ),
            ("WIFI小结论", "WIFI 功能测试通过，吞吐与灵敏度符合规格。"),
            ("WIFI页面顶端结论", "WIFI 测试结论：通过。"),
            ("CPU散热器喷漆状态", "喷漆完整，无脱落"),
            ("tuner屏蔽框喷漆状态", "无喷漆，符合要求"),
        ),
    ),
    (
        "问题清单",
        (
            ("问题清单", "共 1 条：ISSUE-01（提示级）"),
            ("问题编号", "ISSUE-01"),
            ("测试对象", "TCY30 整机待机功耗"),
            ("测试条件", "常温 25°C，220V/50Hz，网络待机"),
            ("观察现象", "待机功耗 0.45 W，接近 0.5 W 目标上限"),
            ("实际结果", "符合规格，无需整改"),
            ("严重程度", "提示"),
            ("处理说明", "已记录并跟踪，不影响放行"),
        ),
    ),
    (
        "审核依据",
        (
            (
                "首页必填字段清单",
                "项目、阶段、报告版本、机型、区域、软件相关FAIL、内部能力限制、"
                "WIFI适用性、CA卡工装温升测试适用性、EMC适用性、JIRA链接",
            ),
            ("必填数据清单", "典型工作功耗、待机功耗、测试结果、EMC合格余量"),
            ("数值字段清单", "典型工作功耗、待机功耗、EMC合格余量"),
            ("未执行项", "无"),
            ("排序依据", "按严重程度降序：致命、严重、一般、提示"),
            ("首页字段一致性", "首页与正文项目、阶段、版本一致"),
        ),
    ),
)

# filename -> (evidence kind, [(label, value), ...]); order defines manifest order.
EVIDENCE_FILES: tuple[tuple[str, str, tuple[tuple[str, str], ...]], ...] = (
    (
        "01-JIRA记录.xls",
        "JIRA_RECORD",
        (
            ("记录类型", "JIRA 项目及链接导出"),
            ("JIRA 项目名称", "TCY30 DS 硬件测试项目（已建立）"),
            ("JIRA 链接", "https://jira.skyworth.com/browse/TCY30-1284"),
            ("链接可访问性", "2026-12-08 14:00 访问正常，页面可打开"),
            ("关联问题单", "TCY30-1284 待机功耗接近上限"),
            ("问题单状态", "已关闭"),
            ("关闭说明", "经测试团队经理评审确认，无需整改"),
        ),
    ),
    (
        "02-上阶段报告.xls",
        "PREVIOUS_STAGE_REPORT",
        (
            ("记录类型", "上阶段（EVT）测试报告摘要"),
            ("上一阶段", "EVT"),
            ("上阶段问题清单", "EVT-01 功耗偏高；EVT-02 WIFI 吞吐不足"),
            ("上阶段问题状态", "EVT-01 已关闭；EVT-02 已关闭"),
            ("回归记录", "EVT 问题在 PP 阶段已回归验证，均通过"),
            ("结论冲突", "无未解释冲突"),
        ),
    ),
    (
        "03-功耗记录.xls",
        "POWER_RECORD",
        (
            ("记录类型", "共享功耗记录导出件"),
            ("典型工作功耗登记值", "7.8 W"),
            ("待机功耗登记值", "0.4 W"),
            ("登记人", "功耗测试组"),
            ("登记日期", "2026-12-08"),
        ),
    ),
    (
        "04-用例映射.xls",
        "REQUIREMENT_OR_CASE_MAPPING",
        (
            ("记录类型", "机型/区域/标准/用例对应表"),
            ("映射标准", "TCY30 区域 DS 2026 版测试标准"),
            ("机型对应用例", "TCY30 → 必测 12 项，本次应测 5 项"),
            ("区域对应要求", "DS → 强制项 3 项"),
            ("应测项清单", "POWER-01、EMC-01、TEMP-01、ONOFF-01、WIFI-01"),
            ("执行状态", "5 项全部执行完成"),
            ("未执行清单", "无"),
        ),
    ),
    (
        "05-纸质记录.xls",
        "PAPER_RECORD",
        (
            ("记录类型", "纸质原始记录扫描件"),
            ("纸质记录编号", "OR-2026-1208-01"),
            ("纸质记录典型功耗", "7.8 W"),
            ("纸质记录待机功耗", "0.4 W"),
            ("纸质记录EMC余量", "6.2 dB"),
            ("纸质与报告一致性", "一致"),
        ),
    ),
    (
        "06-EMC报告.xls",
        "EMC_REPORT",
        (
            ("记录类型", "EMC 测试报告"),
            ("EMC 测试结论", "通过"),
            ("EMC 合格余量登记", "6.2 dB"),
            ("EMC 异常清单", "无"),
            ("EMC 异常对应 JIRA", "无异常，无需登记"),
        ),
    ),
    (
        "07-温升记录.xls",
        "TEMPERATURE_RECORD",
        (
            ("记录类型", "CA 卡工装温升测试记录"),
            ("CA 卡工装温升结果", "42.5 °C，低于 55 °C 限值"),
            ("CPU 散热器喷漆状态记录", "喷漆完整，无脱落"),
            ("tuner 屏蔽框喷漆状态记录", "无喷漆，符合要求"),
            ("温升结论", "通过"),
        ),
    ),
    (
        "08-自动化记录.xls",
        "AUTOMATION_RECORD",
        (
            ("记录类型", "开关机自动化测试记录"),
            ("自动化测试轮次", "500 次循环"),
            ("自动化失败次数", "0"),
            ("自动化结论", "全部通过"),
        ),
    ),
    (
        "09-已发布标准.xls",
        "PUBLISHED_CRITERIA",
        (
            ("标准名称", "硬件测试报告命名与排序标准 R2（已发布）"),
            ("报告命名规则", "文件名 TCY30-DS-硬件测试报告-V1.0.xls；项目/阶段/版本与文件一致"),
            ("版本规则", "报告版本 V1.0，与文件名一致"),
            ("首页必填字段要求", "项目、阶段、报告版本、机型、区域"),
            ("问题排序规则", "按严重程度降序：致命、严重、一般、提示"),
            ("喷漆状态要求", "CPU 散热器喷漆完整；tuner 屏蔽框无喷漆"),
        ),
    ),
)


def _write_workbook(path: Path, rows: tuple[tuple[str, str], ...]) -> None:
    book = xlwt.Workbook(encoding="utf-8")
    sheet = book.add_sheet("数据")
    sheet.col(0).width = 256 * 30
    sheet.col(1).width = 256 * 80
    for index, (label, value) in enumerate(rows):
        sheet.write(index, 0, label)
        sheet.write(index, 1, value)
    book.save(str(path))


def _write_primary(path: Path) -> None:
    book = xlwt.Workbook(encoding="utf-8")
    header = xlwt.easyxf("font: bold on;")
    for sheet_name, rows in PRIMARY_SHEETS:
        sheet = book.add_sheet(sheet_name)
        sheet.col(0).width = 256 * 28
        sheet.col(1).width = 256 * 90
        sheet.write(0, 0, sheet_name, header)
        for index, (label, value) in enumerate(rows, start=1):
            sheet.write(index, 0, label)
            sheet.write(index, 1, value)
    book.save(str(path))


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    _write_primary(HERE / PRIMARY_NAME)
    manifest = []
    for filename, kind, rows in EVIDENCE_FILES:
        _write_workbook(EVIDENCE / filename, rows)
        manifest.append({"evidence_kinds": [kind]})
    (HERE / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {PRIMARY_NAME} and {len(EVIDENCE_FILES)} evidence files")


if __name__ == "__main__":
    main()
