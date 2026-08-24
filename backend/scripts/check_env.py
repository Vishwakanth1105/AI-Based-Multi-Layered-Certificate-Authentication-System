"""Check optional external tooling (Tesseract OCR, Poppler) availability.

Usage (from backend/):  python -m scripts.check_env
"""
import os
import shutil
import sys

from dotenv import load_dotenv  # type: ignore

load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))


def find_tesseract() -> str | None:
    candidate = shutil.which("tesseract")
    if candidate:
        return candidate
    configured = os.getenv("TESSERACT_PATH")
    if configured and os.path.isfile(configured):
        return configured
    for path in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        "/usr/bin/tesseract",
        "/usr/local/bin/tesseract",
    ):
        if os.path.isfile(path):
            return path
    return None


def find_poppler() -> str | None:
    if shutil.which("pdftoppm"):
        return "pdftoppm on PATH"
    configured = os.getenv("POPPLER_PATH")
    if configured and os.path.isdir(configured):
        return configured
    return None


def main() -> int:
    tesseract = find_tesseract()
    poppler = find_poppler()
    print(f"Tesseract: {tesseract or 'NOT FOUND - install it and/or set TESSERACT_PATH'}")
    print(f"Poppler:   {poppler or 'NOT FOUND - install it and/or set POPPLER_PATH'}")
    ok = tesseract is not None
    print("AI/OCR prerequisites:", "OK" if ok else "INCOMPLETE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
