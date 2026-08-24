import os
from typing import Dict
import json

try:
    from app.ai_engine.ocr_extractor import OCRExtractor
    from app.ai_engine.train_model import CertificateClassifier
    AI_DEPENDENCIES_AVAILABLE = True
except ImportError:
    AI_DEPENDENCIES_AVAILABLE = False
    OCRExtractor = None
    CertificateClassifier = None


class CertificateVerifier:
    """Main certificate verification engine combining OCR and ML"""
    
    def __init__(self):
        if not AI_DEPENDENCIES_AVAILABLE:
            raise ImportError(
                "AI dependencies not installed. "
                "Install with: pip install pytesseract scikit-learn pandas opencv-python langchain"
            )
        if OCRExtractor is not None and CertificateClassifier is not None:
            self.ocr_extractor = OCRExtractor()
            self.classifier = CertificateClassifier()
        else:
            raise ImportError("AI components not available")
    
    def verify(self, file_path: str) -> Dict:
        """
        Verify a certificate file
        
        Steps:
        1. Extract text and data using OCR
        2. Run tampering detection using Random Forest
        3. Calculate overall authenticity score
        4. Generate structured result
        
        Args:
            file_path: Path to certificate file (image or PDF)
        
        Returns:
            Dict containing verification results
        """
        try:
            # Step 1: OCR Extraction
            ocr_result = self.ocr_extractor.extract(file_path)
            
            # Step 2: ML Classification
            classification = self.classifier.predict(ocr_result)
            
            # Step 3: Visual analysis (simplified)
            visual_checks = self.perform_visual_checks(ocr_result)
            
            # Step 4: Contextual analysis
            contextual_checks = self.perform_contextual_checks(ocr_result)
            
            # Step 5: Calculate final score
            final_score = self.calculate_final_score(
                classification["confidence_score"],
                visual_checks["score"],
                contextual_checks["score"]
            )
            
            # Step 6: Determine final result
            if final_score > 0.8:
                final_result = "Authentic"
            elif final_score > 0.5:
                final_result = "Suspicious"
            else:
                final_result = "Tampered"
            
            # Compile verification result
            verification_result = {
                "result": final_result,
                "confidence_score": final_score,
                "ocr_data": ocr_result,
                "ml_classification": classification,
                "visual_analysis": visual_checks,
                "contextual_analysis": contextual_checks,
                "extracted_data": json.dumps(ocr_result["parsed_data"]),
                "issues": self.identify_issues(
                    ocr_result,
                    classification,
                    visual_checks,
                    contextual_checks
                )
            }
            
            return verification_result
        
        except Exception as e:
            raise Exception(f"Verification failed: {str(e)}")
    
    def perform_visual_checks(self, ocr_result: Dict) -> Dict:
        """
        Perform visual tampering checks
        
        In production, this would include:
        - Image quality analysis
        - Seal/signature detection
        - Font consistency analysis
        - Color profile analysis
        - Edge detection for cut-paste tampering
        """
        checks = {
            "image_quality": "Good" if ocr_result.get("confidence", 0) > 70 else "Poor",
            "text_clarity": "Clear" if ocr_result.get("confidence", 0) > 60 else "Unclear",
            "seal_detected": False,  # Placeholder
            "signature_detected": False  # Placeholder
        }
        
        # Calculate visual score
        score = 0.0
        if checks["image_quality"] == "Good":
            score += 0.4
        if checks["text_clarity"] == "Clear":
            score += 0.3
        if checks["seal_detected"]:
            score += 0.15
        if checks["signature_detected"]:
            score += 0.15
        
        checks["score"] = score
        return checks
    
    def perform_contextual_checks(self, ocr_result: Dict) -> Dict:
        """
        Perform contextual validation
        
        Checks for:
        - Date validity
        - Institution name validity
        - Field completeness
        - Text coherence
        """
        parsed = ocr_result.get("parsed_data", {})
        
        checks = {
            "has_name": bool(parsed.get("name")),
            "has_institution": bool(parsed.get("institution")),
            "has_date": bool(parsed.get("date")),
            "has_registration_number": bool(parsed.get("registration_number")),
            "keyword_count": len(parsed.get("keywords", []))
        }
        
        # Calculate contextual score
        score = 0.0
        if checks["has_name"]:
            score += 0.25
        if checks["has_institution"]:
            score += 0.25
        if checks["has_date"]:
            score += 0.20
        if checks["has_registration_number"]:
            score += 0.15
        if checks["keyword_count"] >= 3:
            score += 0.15
        
        checks["score"] = score
        return checks
    
    def calculate_final_score(
        self,
        ml_score: float,
        visual_score: float,
        contextual_score: float
    ) -> float:
        """
        Calculate weighted final authenticity score
        
        Weights:
        - ML classification: 50%
        - Visual checks: 25%
        - Contextual checks: 25%
        """
        final_score = (
            ml_score * 0.5 +
            visual_score * 0.25 +
            contextual_score * 0.25
        )
        return round(final_score, 4)
    
    def identify_issues(
        self,
        ocr_result: Dict,
        classification: Dict,
        visual_checks: Dict,
        contextual_checks: Dict
    ) -> list:
        """Identify specific issues found during verification"""
        issues = []
        
        # OCR issues
        if ocr_result.get("confidence", 0) < 60:
            issues.append("Low OCR confidence - image quality may be poor")
        
        # ML issues
        if classification["result"] in ["Suspicious", "Tampered"]:
            issues.append(f"ML model flagged as {classification['result']}")
        
        # Visual issues
        if visual_checks.get("image_quality") == "Poor":
            issues.append("Poor image quality detected")
        
        # Contextual issues
        parsed = ocr_result.get("parsed_data", {})
        if not parsed.get("name"):
            issues.append("Candidate name not found")
        if not parsed.get("institution"):
            issues.append("Issuing institution not identified")
        if not parsed.get("date"):
            issues.append("Date of issuance not found")
        if not parsed.get("registration_number"):
            issues.append("Registration/certificate number missing")
        
        return issues
