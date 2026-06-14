import tempfile
from pathlib import Path


SUPPORTED_IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def extract_from_folder(folder_path: str) -> dict:
    """PDF와 이미지 파일에서 텍스트와 이미지를 추출한다."""
    folder = Path(folder_path)
    result: dict = {"texts": [], "images": []}

    for file in sorted(folder.iterdir()):
        if not file.is_file():
            continue
        ext = file.suffix.lower()
        if ext == ".pdf":
            result["texts"].extend(_pdf_text(str(file)))
            result["images"].extend(_pdf_pages_as_images(str(file)))
        elif ext in SUPPORTED_IMAGES:
            result["images"].append(str(file))

    return result


def _pdf_text(pdf_path: str) -> list[str]:
    try:
        import fitz
        doc = fitz.open(pdf_path)
        texts = []
        for page in doc:
            text = page.get_text().strip()
            if text:
                texts.append(text)
        return texts
    except ImportError:
        print("[경고] PyMuPDF 미설치 — PDF 텍스트 추출 건너뜀")
        return []


def _pdf_pages_as_images(pdf_path: str, max_pages: int = 6) -> list[str]:
    try:
        import fitz
        doc = fitz.open(pdf_path)
        images = []
        for i, page in enumerate(doc):
            if i >= max_pages:
                break
            pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
            tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
            pix.save(tmp.name)
            images.append(tmp.name)
        return images
    except ImportError:
        return []
