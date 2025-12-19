from typing import Dict, Any, List
import json
from .base_agent import BaseAgent, AgentStep, AgentResult, ToolType

class FraudDetectionAgent(BaseAgent):
    """ReAct-style agent for fraud detection"""
    
    SYSTEM_PROMPT = """You are a fraud investigation agent analyzing payment proof screenshots.

You have access to these tools:
1. extract_text(image): Extract all visible text using OCR
2. detect_tampering(image): Detect image manipulation using forensic analysis
3. check_template(image): Compare against known legitimate payment layouts
4. verify_consistency(data): Check internal consistency of extracted information

Your workflow:
1. Extract text and identify key fields (amount, date, reference, names)
2. Run tampering detection to check for digital manipulation
3. Compare layout against legitimate templates
4. Verify consistency of extracted data
5. Synthesize findings into fraud assessment

For each step:
- State what you're doing (Thought)
- Choose which tool to use (Action)
- Interpret the results (Observation)
- Decide next step or conclude (Conclusion)

Be thorough but efficient. Stop when you have enough evidence to make a determination."""

    def __init__(self, tools: Dict[str, Any], vlm_model):
        super().__init__(tools, vlm_model)
        self.reasoning_chain: List[AgentStep] = []
        
    def run(self, image_path: str) -> AgentResult:
        """Execute ReAct-style fraud detection workflow"""
        
        # Initialize tracking
        self.reasoning_chain = []
        fraud_indicators = []
        
        # Step 1: OCR Extraction
        step1 = self._step_extract_text(image_path)
        self.reasoning_chain.append(step1)
        extracted_data = step1.observation.get('structured_data', {})
        
        # Step 2: Tampering Detection
        step2 = self._step_detect_tampering(image_path)
        self.reasoning_chain.append(step2)
        
        if step2.observation.get('is_tampered', False):
            fraud_indicators.append(
                f"Image tampering detected (confidence: {step2.observation['confidence']:.2%})"
            )
        
        # Step 3: Template Matching
        step3 = self._step_check_template(image_path)
        self.reasoning_chain.append(step3)
        
        if not step3.observation.get('matches_template', False):
            fraud_indicators.append(
                f"Layout does not match legitimate templates (similarity: {step3.observation.get('similarity', 0):.2%})"
            )
        
        # Step 4: Consistency Check
        step4 = self._step_verify_consistency(extracted_data)
        self.reasoning_chain.append(step4)
        
        consistency_issues = step4.observation.get('issues', [])
        high_severity = [i for i in consistency_issues if i.get('severity') == 'high']
        
        if high_severity:
            fraud_indicators.extend([
                f"{issue['field']}: {issue['description']}" 
                for issue in high_severity
            ])
        
        # Step 5: VLM Final Analysis
        final_explanation = self._generate_final_explanation(
            image_path, 
            fraud_indicators,
            extracted_data
        )
        
        # Determine fraud status
        is_fraudulent = len(fraud_indicators) >= 2  # At least 2 red flags
        confidence = self._calculate_confidence(fraud_indicators, consistency_issues)
        
        return AgentResult(
            is_fraudulent=is_fraudulent,
            confidence=confidence,
            fraud_indicators=fraud_indicators,
            reasoning_chain=self.reasoning_chain,
            final_explanation=final_explanation
        )
    
    def _step_extract_text(self, image_path: str) -> AgentStep:
        """Step 1: Extract text using OCR"""
        ocr_tool = self.tools['ocr']
        
        # Extract text
        results = ocr_tool.extract_text(image_path)
        structured_data = ocr_tool.extract_structured_data(results)
        
        # Format observation
        observation = {
            'raw_text': [r.text for r in results],
            'structured_data': structured_data,
            'total_fields': len([v for v in structured_data.values() if v])
        }
        
        reasoning = f"Extracted {len(results)} text elements. "
        reasoning += f"Identified {observation['total_fields']} key fields. "
        
        if structured_data.get('amount'):
            reasoning += f"Amount found: {structured_data['amount']}. "
        if structured_data.get('date'):
            reasoning += f"Date found: {structured_data['date']}. "
        
        return AgentStep(
            step_number=1,
            tool_used=ToolType.OCR,
            observation=observation,
            reasoning=reasoning
        )
    
    def _step_detect_tampering(self, image_path: str) -> AgentStep:
        """Step 2: Detect image tampering"""
        tampering_tool = self.tools['tampering']
        
        # Run detection
        result = tampering_tool.detect(image_path)
        
        observation = {
            'confidence': result.confidence,
            'is_tampered': result.is_tampered,
            'tampered_regions': len(result.tampered_regions),
            'regions': result.tampered_regions
        }
        
        reasoning = f"Forensic analysis completed. "
        reasoning += f"Tampering confidence: {result.confidence:.2%}. "
        
        if result.is_tampered:
            reasoning += f"ALERT: Detected {len(result.tampered_regions)} tampered regions. "
            reasoning += "Image shows signs of digital manipulation. "
        else:
            reasoning += "No significant tampering detected. "
        
        return AgentStep(
            step_number=2,
            tool_used=ToolType.TAMPERING,
            observation=observation,
            reasoning=reasoning
        )
    
    def _step_check_template(self, image_path: str) -> AgentStep:
        """Step 3: Check against legitimate templates"""
        template_tool = self.tools['template']
        
        # Check template
        matches = template_tool.check_template(image_path, top_k=3)
        
        observation = {
            'matches': matches,
            'top_similarity': matches[0]['similarity'] if matches else 0.0,
            'matches_template': matches[0]['similarity'] >= 0.85 if matches else False,
            'similarity': matches[0]['similarity'] if matches else 0.0
        }
        
        reasoning = "Compared against known legitimate payment layouts. "
        
        if matches:
            reasoning += f"Best match: {matches[0]['template_id']} "
            reasoning += f"(similarity: {matches[0]['similarity']:.2%}). "
            
            if observation['matches_template']:
                reasoning += "Layout appears legitimate. "
            else:
                reasoning += "WARNING: Layout differs from known templates. "
        else:
            reasoning += "No template database available. "
        
        return AgentStep(
            step_number=3,
            tool_used=ToolType.TEMPLATE,
            observation=observation,
            reasoning=reasoning
        )
    
    def _step_verify_consistency(self, extracted_data: Dict) -> AgentStep:
        """Step 4: Verify data consistency"""
        consistency_tool = self.tools['consistency']
        
        # Check consistency
        issues = consistency_tool.verify_consistency(extracted_data)
        
        observation = {
            'total_issues': len(issues),
            'issues': [
                {
                    'field': i.field,
                    'type': i.issue_type,
                    'description': i.description,
                    'severity': i.severity
                }
                for i in issues
            ],
            'severity_breakdown': {
                'high': len([i for i in issues if i.severity == 'high']),
                'medium': len([i for i in issues if i.severity == 'medium']),
                'low': len([i for i in issues if i.severity == 'low'])
            }
        }
        
        reasoning = f"Consistency check completed. Found {len(issues)} issues. "
        
        high_severity = observation['severity_breakdown']['high']
        if high_severity > 0:
            reasoning += f"ALERT: {high_severity} high-severity inconsistencies detected. "
        else:
            reasoning += "No critical inconsistencies found. "
        
        return AgentStep(
            step_number=4,
            tool_used=ToolType.CONSISTENCY,
            observation=observation,
            reasoning=reasoning
        )
    
    def _generate_final_explanation(
        self, 
        image_path: str, 
        fraud_indicators: List[str],
        extracted_data: Dict
    ) -> str:
        """Generate final explanation using VLM"""
        
        prompt = f"""Based on the forensic analysis of this payment screenshot, provide a final fraud assessment.

**Extracted Data:**
{json.dumps(extracted_data, indent=2)}

**Fraud Indicators Found:**
{chr(10).join(f"- {indicator}" for indicator in fraud_indicators) if fraud_indicators else "None"}

**Your Task:**
1. Summarize the key findings
2. Explain whether this appears to be fraudulent
3. Provide specific reasons for your conclusion
4. Suggest what a human reviewer should verify

Be concise but thorough. Use professional language suitable for a fraud investigation report."""
        
        try:
            explanation = self.vlm.generate_response(prompt, image_path, max_length=512)
            return explanation
        except Exception as e:
            # Fallback if VLM fails
            print(f"⚠ VLM generation failed: {e}")
            return self._generate_fallback_explanation(fraud_indicators, extracted_data)
    
    def _generate_fallback_explanation(
        self, 
        fraud_indicators: List[str],
        extracted_data: Dict
    ) -> str:
        """Generate explanation without VLM"""
        
        if not fraud_indicators:
            return """**Assessment: LEGITIMATE**

This payment screenshot passed all automated checks:
- No image tampering detected
- Layout matches known templates
- Extracted data is internally consistent
- No suspicious patterns identified

**Recommendation:** Low risk. Standard processing recommended."""
        
        explanation = "**Assessment: SUSPICIOUS**\n\n"
        explanation += "The following red flags were identified:\n"
        explanation += "\n".join(f"- {indicator}" for indicator in fraud_indicators)
        explanation += "\n\n**Recommendation:** Manual review required. "
        explanation += "High risk of fraudulent payment proof."
        
        return explanation
    
    def _calculate_confidence(
        self, 
        fraud_indicators: List[str],
        consistency_issues: List
    ) -> float:
        """Calculate confidence score"""
        
        # Base confidence
        base = 0.5
        
        # Adjust for fraud indicators
        indicator_penalty = len(fraud_indicators) * 0.15
        
        # Adjust for consistency issues
        high_severity = len([i for i in consistency_issues if i.get('severity') == 'high'])
        consistency_penalty = high_severity * 0.10
        
        # Calculate final confidence
        confidence = base + indicator_penalty + consistency_penalty
        
        return min(confidence, 1.0)

# Test
if __name__ == "__main__":
    print("✓ Fraud Detection Agent defined")
