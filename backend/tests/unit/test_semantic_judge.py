"""Provider-facing contract of the semantic judge.

These tests pin the request layout that decides whether a reasoning provider can
answer at all: with long evidence the chain of thought consumes the whole token
budget and ``content`` returns empty. The optional ``thinking`` directive is the
switch that keeps such providers responding, so the exact wire shape matters.
"""

from __future__ import annotations

import json
from pathlib import Path

from hw_review.config import get_settings
from hw_review.services.semantic_judge import (
    CODE_EMPTY_CONTENT,
    JudgeRequest,
    OpenAiCompatSemanticJudge,
    RuleJudgementRequest,
)

_RULE = RuleJudgementRequest(
    rule_id="TR-08",
    summary="必填字段是否齐全",
    verifiable_requirement="报告包含全部必填字段",
    required_materials="硬件测试报告",
    confirmed_boundary="仅判断字段是否存在",
)


class _FakeResponse:
    def __init__(self, content: str) -> None:
        self._content = content

    def read(self) -> bytes:
        return json.dumps(
            {"choices": [{"message": {"content": self._content}}]},
            ensure_ascii=False,
        ).encode("utf-8")

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *exc_info: object) -> bool:
        return False


class _CapturingOpener:
    def __init__(self) -> None:
        self.bodies: list[dict] = []

    def __call__(self, request, timeout):
        self.bodies.append(json.loads(request.data.decode("utf-8")))
        return _FakeResponse("")


def _judge(*, disable_thinking: bool) -> tuple[OpenAiCompatSemanticJudge, _CapturingOpener]:
    opener = _CapturingOpener()
    judge = OpenAiCompatSemanticJudge(
        base_url="https://provider.example/v1",
        api_key="test-key",
        model="test-model",
        disable_thinking=disable_thinking,
        opener=opener,
    )
    return judge, opener


def _request() -> JudgeRequest:
    return JudgeRequest(rules=(_RULE,), lines=(), locators={})


def test_disable_thinking_sends_provider_directive() -> None:
    judge, opener = _judge(disable_thinking=True)

    outcome = judge.judge(_request())

    body = opener.bodies[0]
    assert body["thinking"] == {"type": "disabled"}
    # An empty content still degrades instead of surfacing as compliance.
    assert outcome.judgements[0].basis_code == CODE_EMPTY_CONTENT
    assert judge.engine_version.endswith("-prompt1-nothink")


def test_default_request_stays_provider_neutral() -> None:
    judge, opener = _judge(disable_thinking=False)

    judge.judge(_request())

    body = opener.bodies[0]
    assert "thinking" not in body
    assert judge.engine_version.endswith("-prompt1")


def test_disable_thinking_is_opt_in_through_the_environment(monkeypatch) -> None:
    for name in ("LLM_ENABLED", "LLM_DISABLE_THINKING"):
        monkeypatch.delenv(f"HW_REVIEW_{name}", raising=False)

    assert get_settings().llm_disable_thinking is False

    monkeypatch.setenv("HW_REVIEW_LLM_DISABLE_THINKING", "true")
    assert get_settings().llm_disable_thinking is True

    monkeypatch.setenv("HW_REVIEW_LLM_DISABLE_THINKING", "false")
    assert get_settings().llm_disable_thinking is False
