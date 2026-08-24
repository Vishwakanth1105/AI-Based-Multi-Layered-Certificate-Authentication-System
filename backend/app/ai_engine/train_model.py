import os
from typing import Dict, List, Optional
import json

try:
    import numpy as np  # type: ignore
    import pandas as pd  # type: ignore
    from sklearn.ensemble import RandomForestClassifier  # type: ignore
    import joblib  # type: ignore
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    np = None  # type: ignore
    pd = None  # type: ignore
    RandomForestClassifier = None  # type: ignore
    joblib = None  # type: ignore


class CertificateClassifier:
    """Random Forest classifier for certificate authenticity detection"""
    
    def __init__(self, model_path: Optional[str] = None):
        if not ML_AVAILABLE:
            raise ImportError(
                "ML dependencies not installed.\n"
                "Required packages: numpy, pandas, scikit-learn, joblib\n"
                "Install with: pip install numpy pandas scikit-learn joblib"
            )
        
        self.model = None
        self.model_path = model_path
        self.enabled = True
        
        # Try to load pre-trained model if path provided
        if model_path and os.path.exists(model_path):
            try:
                self.model = joblib.load(model_path)  # type: ignore
            except Exception:
                pass  # Will use rule-based fallback
    
    def predict(self, ocr_data: Dict) -> Dict:
        """Predict certificate authenticity"""
        # Extract features from OCR data
        features = self._extract_features(ocr_data)
        
        # If we have a trained model, use it
        if self.model is not None:
            try:
                prediction = self.model.predict([features])[0]
                confidence = float(self.model.predict_proba([features])[0][prediction])
                
                result_map = {0: "Tampered", 1: "Suspicious", 2: "Authentic"}
                return {
                    "result": result_map.get(prediction, "Unknown"),
                    "confidence_score": confidence,
                    "method": "ml_model"
                }
            except Exception:
                pass  # Fall through to rule-based
        
        # Fallback to rule-based classification
        return self._rule_based_classification(ocr_data, features)
    
    def _extract_features(self, ocr_data: Dict) -> List[float]:
        """Extract numerical features from OCR data"""
        parsed = ocr_data.get("parsed_data", {})
        
        features = [
            float(ocr_data.get("confidence", 0) / 100.0),  # OCR confidence
            1.0 if parsed.get("name") else 0.0,  # Has name
            1.0 if parsed.get("institution") else 0.0,  # Has institution
            1.0 if parsed.get("date") else 0.0,  # Has date
            1.0 if parsed.get("registration_number") else 0.0,  # Has reg number
            float(len(parsed.get("keywords", []))) / 10.0,  # Keyword count (normalized)
            float(len(ocr_data.get("raw_text", ""))) / 1000.0,  # Text length (normalized)
        ]
        
        return features
    
    def _rule_based_classification(self, ocr_data: Dict, features: List[float]) -> Dict:
        """Simple rule-based classification as fallback"""
        parsed = ocr_data.get("parsed_data", {})
        
        # Count how many key fields are present
        field_count = sum([
            bool(parsed.get("name")),
            bool(parsed.get("institution")),
            bool(parsed.get("date")),
            bool(parsed.get("registration_number")),
        ])
        
        # Calculate confidence based on OCR quality and field presence
        ocr_confidence = ocr_data.get("confidence", 0) / 100.0
        field_score = field_count / 4.0
        keyword_score = min(len(parsed.get("keywords", [])) / 5.0, 1.0)
        
        # Weighted average
        confidence = (ocr_confidence * 0.4 + field_score * 0.4 + keyword_score * 0.2)
        
        # Classify based on confidence
        if confidence > 0.75:
            result = "Authentic"
        elif confidence > 0.5:
            result = "Suspicious"
        else:
            result = "Tampered"
        
        return {
            "result": result,
            "confidence_score": confidence,
            "method": "rule_based"
        }
