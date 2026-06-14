"""
사용법:
  주제로 생성:      python main.py --topic "2026 AI 트렌드"
  파일로 생성:      python main.py --input input/
  출력 경로 지정:   python main.py --topic "주제" --output output/my.pptx
  로고 지정:        python main.py --topic "주제" --logo assets/logo.png
"""
import argparse
import sys
import os

from generator.content_extractor import extract_from_folder
from generator.slide_planner import plan_slides
from generator.ppt_builder import build_presentation


def main():
    parser = argparse.ArgumentParser(description="AI PPT 자동 생성기")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--topic", "-t", help="PPT 주제 (예: '2026 AI 트렌드')")
    group.add_argument("--input", "-i", help="입력 폴더 (PDF, 이미지 포함)")
    parser.add_argument("--output", "-o", default="output/presentation.pptx",
                        help="출력 파일 경로 (기본값: output/presentation.pptx)")
    parser.add_argument("--logo", "-l", default=None, help="로고 파일 경로 (PNG/JPG)")
    args = parser.parse_args()

    if args.input and not os.path.exists(args.input):
        print(f"[오류] 입력 폴더를 찾을 수 없습니다: {args.input}")
        sys.exit(1)

    print("▶ 슬라이드 내용 기획 중... (Claude API 호출)")

    if args.topic:
        plan = plan_slides(topic=args.topic)
    else:
        print(f"  파일 분석 중: {args.input}")
        content = extract_from_folder(args.input)
        plan = plan_slides(content=content)

    n = len(plan.get("slides", []))
    print(f"  슬라이드 {n}장 계획 완료")

    print("▶ PPT 파일 생성 중...")
    build_presentation(plan, args.output, logo_path=args.logo)


if __name__ == "__main__":
    main()
