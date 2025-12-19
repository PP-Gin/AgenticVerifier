import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.config import settings
from src.models.vlm_loader import VLMLoader
from src.tools.ocr_tool import OCRTool
from src.tools.tampering_detector import TamperingDetector
from src.tools.template_matcher import TemplateMatcher
from src.tools.consistency_checker import ConsistencyChecker
from src.agents.fraud_agent import FraudDetectionAgent

class PaymentVerifier:
    """Main payment verification pipeline"""
    
    def __init__(self, load_vlm: bool = True):
        print("Initializing Payment Verifier...")
        
        # Load VLM (optional for testing)
        self.vlm_loader = None
        if load_vlm:
            try:
                print("Loading VLM model...")
                self.vlm_loader = VLMLoader(settings.VLM_MODEL)
                self.vlm_loader.load_model(device=settings.DEVICE)
            except Exception as e:
                print(f"⚠ VLM loading failed: {e}")
                print("  Continuing without VLM (fallback mode)")
        
        # Initialize tools
        print("Initializing tools...")
        self.tools = {
            'ocr': OCRTool(languages=settings.OCR_LANGUAGES),
            'tampering': TamperingDetector(weights_path=str(settings.TRUFOR_WEIGHTS)),
            'template': TemplateMatcher(),
            'consistency': ConsistencyChecker()
        }
        
        # Initialize agent
        print("Initializing agent...")
        self.agent = FraudDetectionAgent(self.tools, self.vlm_loader)
        
        print("✓ Payment Verifier ready")
    
    def verify(self, image_path: str) -> dict:
        """Verify a payment screenshot"""
        print(f"\nAnalyzing: {image_path}")
        
        # Run agent
        result = self.agent.run(image_path)
        
        # Format output
        output = {
            'image_path': image_path,
            'is_fraudulent': result.is_fraudulent,
            'confidence': result.confidence,
            'status': 'FRAUDULENT' if result.is_fraudulent else 'LEGITIMATE',
            'fraud_indicators': result.fraud_indicators,
            'explanation': result.final_explanation,
            'reasoning_steps': [
                {
                    'step': step.step_number,
                    'tool': step.tool_used.value,
                    'reasoning': step.reasoning,
                    'key_findings': step.observation
                }
                for step in result.reasoning_chain
            ]
        }
        
        return output
    
    def print_result(self, result: dict):
        """Pretty print verification result"""
        print("\n" + "="*80)
        print(f"FRAUD DETECTION RESULT: {result['status']}")
        print(f"Confidence: {result['confidence']:.1%}")
        print("="*80)
        
        if result['fraud_indicators']:
            print("\n🚨 FRAUD INDICATORS:")
            for indicator in result['fraud_indicators']:
                print(f"  • {indicator}")
        
        print("\n📋 REASONING CHAIN:")
        for step in result['reasoning_steps']:
            print(f"\n  Step {step['step']}: {step['tool']}")
            print(f"  {step['reasoning']}")
        
        print("\n📝 FINAL ASSESSMENT:")
        print(result['explanation'])
        print("\n" + "="*80)

# CLI Entry Point
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Verify payment screenshots for fraud')
    parser.add_argument('image', type=str, help='Path to payment screenshot')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    parser.add_argument('--no-vlm', action='store_true', help='Skip VLM loading (faster)')
    
    args = parser.parse_args()
    
    # Initialize verifier
    verifier = PaymentVerifier(load_vlm=not args.no_vlm)
    
    # Run verification
    result = verifier.verify(args.image)
    
    # Output
    if args.json:
        import json
        print(json.dumps(result, indent=2))
    else:
        verifier.print_result(result)
