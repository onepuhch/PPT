"""
사용법:
  python extract.py --input input/자료.pdf
  python extract.py --input input/              # 폴더 내 PDF/이미지 전체
  python extract.py --input input/ --output output/my_content.json
"""
import argparse
import json
import os
import sys
from datetime import date

from generator.content_extractor import extract_from_folder
from generator.table_extractor import extract


def main():
    parser = argparse.ArgumentParser(description="PDF/이미지에서 표·핵심 내용을 추출해 JSON으로 저장")
    parser.add_argument("--input", "-i", required=True,
                        help="입력 파일 또는 폴더 경로 (PDF, PNG, JPG 등)")
    parser.add_argument("--output", "-o", default="output/content.json",
                        help="출력 JSON 경로 (기본값: output/content.json)")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[오류] 경로를 찾을 수 없습니다: {args.input}")
        sys.exit(1)

    # 파일 하나면 임시 폴더처럼 처리
    if os.path.isfile(args.input):
        input_dir = os.path.dirname(args.input) or "."
        # 해당 파일만 처리하기 위해 content_extractor를 직접 호출
        from pathlib import Path
        from generator.content_extractor import _pdf_text, _pdf_pages_as_images, SUPPORTED_IMAGES
        p = Path(args.input)
        content: dict = {"texts": [], "images": []}
        if p.suffix.lower() == ".pdf":
            content["texts"] = _pdf_text(str(p))
            content["images"] = _pdf_pages_as_images(str(p))
        elif p.suffix.lower() in SUPPORTED_IMAGES:
            content["images"] = [str(p)]
        source_name = p.name
    else:
        print(f"▶ 파일 분석 중: {args.input}")
        content = extract_from_folder(args.input)
        source_name = os.path.basename(args.input.rstrip("/\\"))

    print("▶ 표·핵심 내용 추출 중... (Claude API 호출)")
    result = extract(content)
    result["source"] = source_name
    result["extracted_at"] = str(date.today())

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    tables = len(result.get("tables", []))
    charts = len(result.get("charts", []))
    slides = len(result.get("suggested_slides", []))
    print(f"\n✓ 추출 완료: {args.output}")
    print(f"  표 {tables}개 · 차트 {charts}개 · 슬라이드 제안 {slides}장")
    print("\n다음 단계: 회사 Claude Code에서 /GWS 로 슬라이드 생성")
    print(f"  예시 프롬프트 → README.md 참고")


if __name__ == "__main__":
    main()
