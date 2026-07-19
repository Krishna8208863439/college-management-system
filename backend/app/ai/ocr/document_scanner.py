"""
OCR Document Scanner using Tesseract + EasyOCR.

Use cases:
  - Scan admission documents (marksheets, certificates)
  - Extract text from uploaded PDFs/images
  - Auto-populate student data from scanned forms
"""
import io
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class DocumentScanner:
    """OCR engine supporting Tesseract and EasyOCR backends."""

    def __init__(self):
        self._tesseract_available = self._check_tesseract()
        self._easyocr_available = self._check_easyocr()
        self._reader = None

        if self._easyocr_available:
            self._load_easyocr()

    def _check_tesseract(self) -> bool:
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            logger.warning("Tesseract not available.")
            return False

    def _check_easyocr(self) -> bool:
        try:
            import easyocr  # noqa
            return True
        except ImportError:
            logger.warning("EasyOCR not available.")
            return False

    def _load_easyocr(self) -> None:
        try:
            import easyocr
            self._reader = easyocr.Reader(["en"], verbose=False)
            logger.info("EasyOCR loaded with English language model.")
        except Exception as e:
            logger.error(f"EasyOCR init failed: {e}")
            self._easyocr_available = False

    def extract_text(self, image_bytes: bytes, language: str = "eng") -> str:
        """
        Extract all text from an image.
        Tries EasyOCR first (better accuracy), falls back to Tesseract.
        """
        if self._easyocr_available and self._reader:
            return self._extract_easyocr(image_bytes)
        elif self._tesseract_available:
            return self._extract_tesseract(image_bytes, language)
        else:
            logger.warning("No OCR engine available. Returning empty string.")
            return ""

    def _extract_easyocr(self, image_bytes: bytes) -> str:
        """Extract text using EasyOCR."""
        import numpy as np
        import cv2
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return ""
        results = self._reader.readtext(img, detail=0, paragraph=True)
        return "\n".join(results)

    def _extract_tesseract(self, image_bytes: bytes, language: str) -> str:
        """Extract text using Tesseract OCR."""
        import pytesseract
        from PIL import Image
        img = Image.open(io.BytesIO(image_bytes))
        return pytesseract.image_to_string(img, lang=language)

    def extract_student_data(self, image_bytes: bytes) -> dict:
        """
        Attempt to extract structured student data from a scanned document.
        Returns a best-effort dictionary of extracted fields.
        """
        raw_text = self.extract_text(image_bytes)
        return self._parse_student_fields(raw_text)

    def _parse_student_fields(self, text: str) -> dict:
        """Simple regex-based field extraction from OCR text."""
        import re
        result: dict = {"raw_text": text, "extracted_fields": {}}
        fields = result["extracted_fields"]

        # Name patterns
        name_match = re.search(
            r"(?:Name|Student Name|Full Name)[:\s]+([A-Za-z\s]{5,50})",
            text, re.IGNORECASE
        )
        if name_match:
            fields["name"] = name_match.group(1).strip()

        # Roll/Registration number
        roll_match = re.search(
            r"(?:Roll No|Registration No|Enroll(?:ment)? No)[:\s.]+([A-Z0-9/-]{4,20})",
            text, re.IGNORECASE
        )
        if roll_match:
            fields["roll_number"] = roll_match.group(1).strip()

        # Date of birth
        dob_match = re.search(
            r"(?:D\.?O\.?B|Date of Birth)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            text, re.IGNORECASE
        )
        if dob_match:
            fields["dob"] = dob_match.group(1).strip()

        # Percentage / marks
        marks_match = re.search(r"(\d{2,3}\.?\d*)\s*%", text)
        if marks_match:
            fields["percentage"] = float(marks_match.group(1))

        # Email
        email_match = re.search(
            r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text
        )
        if email_match:
            fields["email"] = email_match.group(0)

        # Phone
        phone_match = re.search(r"(?:\+91)?[6-9]\d{9}", text)
        if phone_match:
            fields["phone"] = phone_match.group(0)

        return result

    def extract_from_pdf(self, pdf_bytes: bytes) -> str:
        """Extract text from a PDF file (first 5 pages)."""
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
            texts = []
            for page in reader.pages[:5]:
                texts.append(page.extract_text() or "")
            return "\n".join(texts)
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            return ""


# Global singleton
document_scanner = DocumentScanner()
