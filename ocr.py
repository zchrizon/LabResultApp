from pathlib import Path

from PyPDF2 import PdfReader


def extract_text_from_file(path: str) -> str:
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return _extract_from_pdf(file_path)
    if suffix in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}:
        return _extract_from_image(file_path)
    raise ValueError("Unsupported file type")


def _extract_from_pdf(path: Path) -> str:
    with path.open("rb") as file_obj:
        reader = PdfReader(file_obj)
        texts = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            texts.append(page_text)
    return "\n".join(texts)


def _extract_from_image(path: Path) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "pytesseract and pillow are required for image OCR"
        ) from exc
    image = Image.open(path)
    return pytesseract.image_to_string(image)

