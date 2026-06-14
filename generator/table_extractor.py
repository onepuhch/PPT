"""
PDF/이미지에서 표·차트·핵심 내용을 추출해 구조화된 JSON을 반환한다.
추출 결과는 /GWS 스킬로 Google Slides에 삽입하는 데 사용된다.
"""
import json
import re
import llm_client

SYSTEM_PROMPT = """당신은 비즈니스 문서에서 표, 차트, 핵심 수치를 정확하게 추출하는 전문가입니다.

## 추출 규칙
- 표는 헤더와 행 데이터를 그대로 보존할 것
- 숫자, 단위, 날짜를 정확히 추출할 것
- 표/차트가 없는 경우 key_points에 핵심 내용을 정리할 것
- suggested_slides는 추출된 내용을 어떻게 슬라이드에 배치할지 제안

## 출력 규칙
- 순수 JSON만 출력 (마크다운 코드블록 없이)
- 한국어로 작성

## JSON 스키마
{
  "source": "파일명",
  "tables": [
    {
      "id": 0,
      "title": "표 제목 (없으면 내용으로 추론)",
      "headers": ["열1", "열2", "열3"],
      "rows": [["값1", "값2", "값3"]],
      "notes": "표 하단 주석 또는 출처 (없으면 빈 문자열)"
    }
  ],
  "charts": [
    {
      "id": 0,
      "title": "차트 제목",
      "type": "bar | line | pie | other",
      "description": "차트가 보여주는 내용 요약",
      "key_values": [{"label": "항목명", "value": "수치"}]
    }
  ],
  "key_points": ["핵심 내용 1", "핵심 내용 2"],
  "suggested_slides": [
    {
      "slide_title": "슬라이드 제목 (결론 중심 한 문장)",
      "content_type": "table | chart | text",
      "content_id": 0,
      "key_message": "이 슬라이드의 핵심 메시지"
    }
  ]
}
"""


def extract(content: dict) -> dict:
    texts = content.get("texts", [])
    images = content.get("images", [])

    text_block = "\n\n---\n\n".join(texts[:10])
    prompt = (
        "다음 자료에서 표, 차트, 핵심 내용을 모두 추출해주세요.\n\n"
        f"## 텍스트 내용\n{text_block or '(첨부 이미지 참고)'}"
    )

    response = llm_client.chat(
        prompt=prompt,
        images=images[:6],
        system=SYSTEM_PROMPT,
    )
    return _parse(response)


def _parse(response: str) -> dict:
    text = re.sub(r"^```(?:json)?\s*", "", response.strip())
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError(f"유효한 JSON을 받지 못했습니다.\n\n응답:\n{text[:600]}")
