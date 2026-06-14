import json
import re
import llm_client

SYSTEM_PROMPT = """당신은 카카오뱅크 비즈니스 보고용 PPT 슬라이드를 기획하는 전문 컨설턴트입니다.

## 디자인 원칙
- 슬라이드 제목은 반드시 결론 중심 한 문장 (3초 안에 핵심 파악 가능)
- 불릿 포인트 단순 나열 금지 — 구조화된 레이아웃 사용
- 빈 공간 없이 본문 영역을 풍부하게 채울 것
- 컬러: #1D1D1F(제목), #0066CC(강조/포인트), #6E6E73(보조텍스트)

## 슬라이드 유형
- cover: 표지
- executive_summary: 핵심 메시지 3개 + 시사점
- chapter_divider: 챕터 구분 (필요시만 사용)
- analysis: 왼쪽 인사이트+불릿 / 오른쪽 표 / 하단 시사점
- kpi: 3~5개 지표 카드 + 해석
- issue: 이슈 현황·원인·대응 구조화
- roadmap: 단계별 계획/일정

## 출력 규칙
- 반드시 순수 JSON만 출력 (마크다운 코드블록 없이)
- 슬라이드 수: 8~12장 (표지 + Executive Summary + 본문 + 결론)
- 한국어로 작성

## JSON 스키마
{
  "presentation_title": "string",
  "slides": [
    {"type": "cover", "title": "string", "subtitle": "string", "author": "string", "date": "string"},
    {"type": "executive_summary", "chapter": "string", "title": "string", "subtitle": "string",
     "key_messages": ["string", "string", "string"], "implications": "string"},
    {"type": "chapter_divider", "chapter_number": "string", "chapter_title": "string", "description": "string"},
    {"type": "analysis", "chapter": "string", "title": "string", "subtitle": "string",
     "insight": "string", "bullets": ["string", "string", "string"],
     "table": {"headers": ["string"], "rows": [["string"]]},
     "implication": "string"},
    {"type": "kpi", "chapter": "string", "title": "string", "subtitle": "string",
     "metrics": [{"label": "string", "value": "string", "unit": "string", "delta": "string"}],
     "interpretation": "string"},
    {"type": "issue", "chapter": "string", "title": "string", "subtitle": "string",
     "issue_statement": "string",
     "items": [{"category": "string", "content": "string"}],
     "response": "string"},
    {"type": "roadmap", "chapter": "string", "title": "string", "subtitle": "string",
     "phases": [{"name": "string", "period": "string", "deliverables": ["string"], "status": "string"}],
     "note": "string"}
  ]
}
"""


def plan_slides(content: dict | None = None, topic: str | None = None) -> dict:
    if topic:
        prompt = (
            f"다음 주제로 비즈니스 보고용 PPT를 기획해주세요: {topic}\n\n"
            "표지 + Executive Summary + 본문(분석/KPI/이슈 등) + 결론 순서로 구성하세요."
        )
        response = llm_client.chat(prompt=prompt, system=SYSTEM_PROMPT)
    else:
        assert content is not None
        texts = content.get("texts", [])
        images = content.get("images", [])

        text_block = "\n\n---\n\n".join(texts[:10])
        prompt = (
            "다음 자료를 분석하여 비즈니스 보고용 PPT를 기획해주세요.\n\n"
            f"## 자료 내용\n{text_block or '(텍스트 없음 — 첨부 이미지 참고)'}\n\n"
            "표지 + Executive Summary + 본문 + 결론 구성으로 만들어주세요."
        )
        response = llm_client.chat(
            prompt=prompt,
            images=images[:5],
            system=SYSTEM_PROMPT,
        )

    return _parse(response)


def _parse(response: str) -> dict:
    text = response.strip()
    # 마크다운 코드블록 제거
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError(f"LLM이 유효한 JSON을 반환하지 않았습니다.\n\n응답:\n{text[:600]}")
