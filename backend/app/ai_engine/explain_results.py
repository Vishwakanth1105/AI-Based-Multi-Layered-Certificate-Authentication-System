from typing import Dict
import os


class ExplanationGenerator:
    """Generate human-readable explanations for verification results"""
    
    def __init__(self):
        # Template-based explanation generator (no AI dependencies required)
        self.enabled = True  # Always enabled with template mode
    
    def generate_explanation(self, verification_result: Dict) -> str:
        """
        Generate a human-readable explanation of the verification results
        
        Args:
            verification_result: The complete verification result dictionary
        
        Returns:
            str: Human-readable explanation
        """
        return self._generate_template_explanation(verification_result)
    
    def _generate_template_explanation(self, result: Dict) -> str:
        """Generate explanation using template (fallback when OpenAI is not available)"""
        
        final_result = result.get("result", "Unknown")
        confidence = result.get("confidence_score", 0)
        parsed_data = result.get("ocr_data", {}).get("parsed_data", {})
        issues = result.get("issues", [])
        
        # Build explanation
        explanation_parts = []
        
        # Overall Assessment
        if final_result == "Authentic":
            explanation_parts.append(
                f"✓ VERIFICATION PASSED (Confidence: {confidence * 100:.1f}%)\n\n"
                "The certificate appears to be AUTHENTIC based on our multi-layer analysis. "
                "Our AI system has analyzed the document's text quality, structural elements, "
                "and contextual information."
            )
        elif final_result == "Suspicious":
            explanation_parts.append(
                f"⚠ VERIFICATION FLAGGED (Confidence: {confidence * 100:.1f}%)\n\n"
                "The certificate has been flagged as SUSPICIOUS. While not definitively fake, "
                "certain anomalies were detected that warrant further manual review."
            )
        else:
            explanation_parts.append(
                f"✗ VERIFICATION FAILED (Confidence: {confidence * 100:.1f}%)\n\n"
                "The certificate appears to be TAMPERED or FAKE based on our analysis. "
                "Significant issues were detected that indicate potential forgery."
            )
        
        # Extracted Information
        explanation_parts.append("\n\nEXTRACTED INFORMATION:")
        if parsed_data.get("name"):
            explanation_parts.append(f"• Candidate Name: {parsed_data['name']}")
        if parsed_data.get("institution"):
            explanation_parts.append(f"• Institution: {parsed_data['institution']}")
        if parsed_data.get("degree"):
            explanation_parts.append(f"• Degree/Qualification: {parsed_data['degree']}")
        if parsed_data.get("date"):
            explanation_parts.append(f"• Date Issued: {parsed_data['date']}")
        if parsed_data.get("registration_number"):
            explanation_parts.append(f"• Registration Number: {parsed_data['registration_number']}")
        
        # Issues Identified
        if issues:
            explanation_parts.append("\n\nISSUES IDENTIFIED:")
            for issue in issues:
                explanation_parts.append(f"• {issue}")
        
        # Recommendation
        explanation_parts.append("\n\nRECOMMENDATION:")
        if final_result == "Authentic":
            explanation_parts.append(
                "This certificate can be considered valid for recruitment purposes. "
                "However, we recommend verifying critical details with the issuing institution "
                "for high-stakes positions."
            )
        elif final_result == "Suspicious":
            explanation_parts.append(
                "Manual verification is strongly recommended. Contact the issuing institution "
                "directly to confirm the certificate's authenticity before making hiring decisions."
            )
        else:
            explanation_parts.append(
                "Do NOT accept this certificate. The level of tampering detected suggests this is "
                "likely a forged document. We recommend requesting the candidate to provide an "
                "original certificate or direct verification from the institution."
            )
        
        return "\n".join(explanation_parts)
    
    def generate_summary(self, verification_result: Dict) -> str:
        """Generate a brief summary (1-2 sentences)"""
        result = verification_result.get("result", "Unknown")
        confidence = verification_result.get("confidence_score", 0)
        
        if result == "Authentic":
            return f"Certificate verified as authentic with {confidence * 100:.1f}% confidence."
        elif result == "Suspicious":
            return f"Certificate flagged as suspicious ({confidence * 100:.1f}% confidence). Manual review recommended."
        else:
            return f"Certificate likely tampered or fake ({confidence * 100:.1f}% confidence). Verification failed."
