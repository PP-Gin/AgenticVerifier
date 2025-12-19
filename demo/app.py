import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import gradio as gr
from src.main import PaymentVerifier
from PIL import Image
import numpy as np
import cv2
import json

class DemoApp:
    """Gradio demo application"""
    
    def __init__(self):
        print("Initializing demo...")
        self.verifier = PaymentVerifier(load_vlm=False)  # Start without VLM for faster loading
        print("✓ Demo ready")
    
    def process_image(self, image):
        """Process uploaded image"""
        if image is None:
            return None, None, "Please upload an image"
        
        # Save temporarily
        temp_path = "temp_upload.png"
        Image.fromarray(image).save(temp_path)
        
        # Run verification
        result = self.verifier.verify(temp_path)
        
        # Create visualization
        viz_image = self.create_visualization(temp_path, result)
        
        # Format text output
        text_output = self.format_output(result)
        
        # Format JSON
        json_output = json.dumps(result, indent=2)
        
        return viz_image, text_output, json_output
    
    def create_visualization(self, image_path: str, result: dict):
        """Create annotated visualization"""
        # Load image
        img = cv2.imread(image_path)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Add overlay
        overlay = img.copy()
        
        # Status banner
        status = result['status']
        color = (220, 38, 38) if status == 'FRAUDULENT' else (34, 197, 94)
        
        cv2.rectangle(overlay, (0, 0), (img.shape[1], 80), color, -1)
        cv2.putText(
            overlay, 
            f"{status} ({result['confidence']:.0%})",
            (20, 55),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (255, 255, 255),
            3
        )
        
        # Blend
        result_img = cv2.addWeighted(img, 0.7, overlay, 0.3, 0)
        
        return result_img
    
    def format_output(self, result: dict) -> str:
        """Format text output"""
        output = []
        output.append(f"# Fraud Detection Result\n")
        output.append(f"**Status:** {result['status']}")
        output.append(f"**Confidence:** {result['confidence']:.1%}\n")
        
        if result['fraud_indicators']:
            output.append("## 🚨 Fraud Indicators")
            for indicator in result['fraud_indicators']:
                output.append(f"- {indicator}")
            output.append("")
        
        output.append("## 📋 Analysis Steps")
        for step in result['reasoning_steps']:
            output.append(f"\n**Step {step['step']}: {step['tool']}**")
            output.append(step['reasoning'])
        
        output.append(f"\n## 📝 Final Assessment")
        output.append(result['explanation'])
        
        return "\n".join(output)
    
    def create_interface(self):
        """Create Gradio interface"""
        
        with gr.Blocks(title="Payment Fraud Detector", theme=gr.themes.Soft()) as demo:
            gr.Markdown("""
            # 🔍 Agentic Payment Proof Verifier
            
            Upload a payment screenshot to analyze for potential fraud using multi-step AI forensic analysis.
            
            **What this system checks:**
            - Image tampering detection (using TruFor)
            - Text extraction and verification (using OCR)
            - Layout matching against legitimate templates (using CLIP)
            - Internal consistency of payment details
            - AI-powered reasoning and explanation
            """)
            
            with gr.Row():
                with gr.Column(scale=1):
                    input_image = gr.Image(label="Upload Payment Screenshot")
                    analyze_btn = gr.Button("🔍 Analyze", variant="primary", size="lg")
                    
                    gr.Markdown("### Example Images")
                    gr.Markdown("_Generate example images using:_ `python scripts/generate_dataset.py`")
                
                with gr.Column(scale=1):
                    output_image = gr.Image(label="Analysis Result")
            
            with gr.Row():
                with gr.Column():
                    output_text = gr.Markdown(label="Detailed Analysis")
                
                with gr.Column():
                    output_json = gr.Code(label="JSON Output", language="json")
            
            # Connect components
            analyze_btn.click(
                fn=self.process_image,
                inputs=[input_image],
                outputs=[output_image, output_text, output_json]
            )
            
            gr.Markdown("""
            ---
            ### About This System
            
            This is an **agentic AI system** that combines multiple specialized tools:
            - **TruFor** for pixel-level manipulation detection
            - **Qwen2.5-VL** for document understanding and reasoning
            - **EasyOCR** for text extraction
            - **CLIP** for template matching
            
            The agent follows a ReAct-style workflow, making step-by-step decisions about which tools to use
            and how to interpret their results. Each analysis is fully transparent and explainable.
            
            **Built for:** Binance Data Scientist Application | **Tech Stack:** Python, PyTorch, Gradio
            """)
        
        return demo
    
    def launch(self, share: bool = False):
        """Launch demo"""
        demo = self.create_interface()
        demo.launch(share=share, server_port=7860)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--share', action='store_true', help='Create public sharing link')
    args = parser.parse_args()
    
    app = DemoApp()
    app.launch(share=args.share)
