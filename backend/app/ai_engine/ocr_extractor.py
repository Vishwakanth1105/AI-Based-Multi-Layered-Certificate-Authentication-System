import os
import re
import json
from typing import Dict, Optional

try:
    import pytesseract  # type: ignore
    from PIL import Image  # type: ignore
    import cv2  # type: ignore
    import numpy as np  # type: ignore
    from pdf2image import convert_from_path  # type: ignore
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    pytesseract = None  # type: ignore
    Image = None  # type: ignore
    cv2 = None  # type: ignore
    np = None  # type: ignore
    convert_from_path = None  # type: ignore


class OCRExtractor:
    """Extract text and structural data from certificate images/PDFs"""
    
    def __init__(self):
        if not OCR_AVAILABLE:
            raise ImportError(
                "OCR dependencies not installed.\n"
                "Required packages: pytesseract, Pillow, opencv-python, numpy, pdf2image\n"
                "Install with: pip install pytesseract pillow opencv-python numpy pdf2image\n"
                "Also install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki"
            )
        
        # Set Tesseract path from environment variable if available
        tesseract_path = os.getenv('TESSERACT_PATH')
        if tesseract_path and os.path.exists(tesseract_path):
            pytesseract.pytesseract.tesseract_cmd = tesseract_path  # type: ignore
        
        # Set Poppler path from environment variable if available
        self.poppler_path = os.getenv('POPPLER_PATH')
        
        self.enabled = True
    
    def extract(self, file_path: str) -> Dict:
        """Main extraction method - detects file type and extracts accordingly"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self._extract_from_pdf(file_path)
        elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
            return self._extract_from_image(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def _extract_from_image(self, image_path: str) -> Dict:
        """Extract text from image file"""
        # Read image
        image = Image.open(image_path)  # type: ignore
        
        # Perform OCR
        text = pytesseract.image_to_string(image)  # type: ignore
        confidence = self._calculate_confidence(image)
        
        # Parse extracted text
        parsed_data = self._parse_certificate_text(text)
        
        return {
            "raw_text": text,
            "confidence": confidence,
            "parsed_data": parsed_data,
            "file_type": "image"
        }
    
    def _extract_from_pdf(self, pdf_path: str) -> Dict:
        """Extract text from PDF file"""
        # Convert PDF to images
        try:
            if self.poppler_path and os.path.exists(self.poppler_path):
                images = convert_from_path(pdf_path, poppler_path=self.poppler_path)  # type: ignore
            else:
                images = convert_from_path(pdf_path)  # type: ignore
        except Exception as e:
            raise ValueError(
                f"Could not convert PDF to images: {str(e)}. "
                "Make sure Poppler is installed and POPPLER_PATH is set in .env file."
            )
        
        if not images:
            raise ValueError("Could not extract images from PDF")
        
        # Extract text from first page (certificates are usually single page)
        first_page = images[0]
        text = pytesseract.image_to_string(first_page)  # type: ignore
        confidence = self._calculate_confidence(first_page)
        
        # Parse extracted text
        parsed_data = self._parse_certificate_text(text)
        
        return {
            "raw_text": text,
            "confidence": confidence,
            "parsed_data": parsed_data,
            "file_type": "pdf"
        }
    
    def _calculate_confidence(self, image) -> float:
        """Calculate OCR confidence score"""
        try:
            # Get detailed OCR data
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)  # type: ignore
            confidences = [int(conf) for conf in data['conf'] if conf != '-1']
            
            if confidences:
                return sum(confidences) / len(confidences)
            return 0.0
        except Exception:
            return 70.0  # Default confidence
    
    def _parse_certificate_text(self, text: str) -> Dict:
        """Parse certificate text and extract structured data"""
        parsed = {
            "name": None,
            "institution": None,
            "degree": None,
            "date": None,
            "registration_number": None,
            "keywords": []
        }
        
        lines = text.split('\n')
        text_lower = text.lower()
        
        # Extract name (usually after "awarded to", "this is to certify", etc.)
        name_patterns = [
            r'(?:awarded to|presented to|this is to certify that)\s+([A-Z][a-z]+(?: [A-Z][a-z]+)+)',
            r'(?:name|student)[:\s]+([A-Z][a-z]+(?: [A-Z][a-z]+)+)'
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                parsed["name"] = match.group(1).strip()
                break
        
        # Extract institution
        institution_keywords = ['university', 'college', 'institute', 'academy', 'school']
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in institution_keywords):
                if len(line.strip()) > 5:  # Avoid very short lines
                    parsed["institution"] = line.strip()
                    break
        
        # Extract degree/qualification
        degree_keywords = ['bachelor', 'master', 'diploma', 'certificate', 'degree', 'phd', 'doctorate']
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in degree_keywords):
                if len(line.strip()) > 5:
                    parsed["degree"] = line.strip()
                    break
        
        # Extract date
        date_patterns = [
            r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',
            r'\b([A-Z][a-z]+ \d{1,2},? \d{4})\b',
            r'\b(\d{1,2} [A-Z][a-z]+ \d{4})\b'
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                parsed["date"] = match.group(1)
                break
        
        # Extract registration/certificate number
        reg_patterns = [
            r'(?:registration|certificate|reg|cert)[\s#:No.]+([A-Z0-9-]+)',
            r'\b([A-Z]{2,}[0-9]{4,})\b'
        ]
        for pattern in reg_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                parsed["registration_number"] = match.group(1)
                break
        
        # Extract keywords
        common_cert_keywords = [
            'certificate', 'awarded', 'achievement', 'completion', 'excellence',
            'honor', 'recognition', 'qualification', 'accredited', 'verified'
        ]
        parsed["keywords"] = [kw for kw in common_cert_keywords if kw in text_lower]
        
        return parsed
