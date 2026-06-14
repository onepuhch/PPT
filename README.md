# AI PPT 자동화 도구

PDF·이미지 자료에서 표와 핵심 내용을 추출하고, Google Slides 회사 양식에 반영하는 워크플로우.

---

## 전체 흐름

```
① 로컬 (집 또는 회사)
   PDF / 이미지
       ↓
   python extract.py --input input/자료.pdf
       ↓
   output/content.json  ← 표·차트·핵심내용 구조화

② 회사 Claude Code
   content.json 읽기 + /GWS 스킬
       ↓
   회사 Google Slides 양식에 내용 삽입
```

---

## 폴더 구조

```
PPT/
├── extract.py                    # 메인 실행 파일
├── config.py                     # API 설정 (PROVIDER, API_KEY, MODEL)
├── llm_client.py                 # Anthropic / OpenAI-compatible 통합 클라이언트
├── generator/
│   ├── content_extractor.py      # PDF·이미지 파일 읽기 (PyMuPDF)
│   └── table_extractor.py        # Claude로 표·차트·핵심내용 추출
├── input/                        # 분석할 PDF·이미지 파일 넣는 곳
├── output/                       # 추출된 content.json 저장 위치
├── assets/                       # 로고 등 고정 에셋
└── .env.example                  # 환경변수 설정 예시
```

---

## 설치 및 세팅

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 환경변수 설정

`.env.example`을 `.env`로 복사한 뒤 수정:

```bash
cp .env.example .env
```

**집 (Anthropic 직접 연결):**
```
PROVIDER=anthropic
API_KEY=sk-ant-...
MODEL=claude-sonnet-4-6
```

**회사 (LLM Gateway, OpenAI-compatible):**
```
PROVIDER=openai
API_KEY=게이트웨이_키
BASE_URL=https://회사-gateway-주소/v1
MODEL=claude-sonnet-4-6
```

---

## 사용법

### PDF 한 파일 추출

```bash
python extract.py --input input/자료.pdf
```

### 폴더 전체 추출

```bash
python extract.py --input input/
```

### 출력 경로 지정

```bash
python extract.py --input input/자료.pdf --output output/2분기보고.json
```

---

## 출력 JSON 구조 (content.json)

```json
{
  "source": "자료.pdf",
  "extracted_at": "2026-06-14",
  "tables": [
    {
      "id": 0,
      "title": "표 제목",
      "headers": ["구분", "1분기", "2분기"],
      "rows": [
        ["대출 잔액", "12.3조", "13.1조"],
        ["증감률", "+4.2%", "+6.5%"]
      ],
      "notes": "단위: 조원, 전년 동기 대비"
    }
  ],
  "charts": [
    {
      "id": 0,
      "title": "월별 신규 대출 추이",
      "type": "line",
      "description": "1월~6월 신규 대출 지속 증가세",
      "key_values": [
        {"label": "1월", "value": "2.1조"},
        {"label": "6월", "value": "2.8조"}
      ]
    }
  ],
  "key_points": [
    "2분기 대출 잔액 전분기 대비 6.5% 증가",
    "MZ 고객 비중 42%로 전년 대비 3%p 상승"
  ],
  "suggested_slides": [
    {
      "slide_title": "2분기 대출 잔액 전분기 대비 6.5% 증가",
      "content_type": "table",
      "content_id": 0,
      "key_message": "성장세 지속, 3분기 목표 달성 가능성 높음"
    }
  ]
}
```

---

## 2단계: /GWS로 Google Slides 생성

`content.json` 추출 완료 후, 회사 Claude Code에서 아래 프롬프트 사용:

### 기본 프롬프트

```
output/content.json 파일을 읽어서 /GWS로 아래 작업을 해줘:

1. [회사 Google Slides 양식 URL 또는 파일명] 복사해서 새 슬라이드 만들기
2. suggested_slides 순서대로 슬라이드 추가
3. 각 슬라이드에:
   - slide_title을 슬라이드 제목으로
   - content_type이 table이면 tables[content_id] 데이터로 표 생성
   - content_type이 chart이면 charts[content_id] 내용을 텍스트로 요약 삽입
   - key_message를 슬라이드 하단 시사점 영역에 삽입
```

### 특정 표만 넣을 때

```
content.json의 tables[0] 표를 /GWS로 현재 슬라이드 3페이지에 삽입해줘.
헤더는 회색 배경, 데이터 행은 흰색/연회색 교차로 스타일링해줘.
```

---

## 지원 파일 형식

| 형식 | 지원 여부 | 비고 |
|------|-----------|------|
| PDF  | ✅ | 텍스트 + 페이지 이미지로 분석 |
| PNG / JPG / WEBP | ✅ | Claude Vision으로 분석 |
| SVG  | ❌ | PNG로 변환 후 사용 |
| PPTX | ❌ | PDF로 변환 후 사용 |

---

## LLM 설정 전환 (집 ↔ 회사)

`.env` 파일 한 줄만 바꾸면 됩니다:

```
# 집
PROVIDER=anthropic

# 회사
PROVIDER=openai
BASE_URL=https://회사-gateway-주소/v1
```
