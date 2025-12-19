import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from typing import Optional

class VLMLoader:
    """Load and manage VLM models"""
    
    def __init__(self, model_name: str = "Qwen/Qwen2-VL-2B-Instruct"):
        self.model_name = model_name
        self.model: Optional[Qwen2VLForConditionalGeneration] = None
        self.processor: Optional[AutoProcessor] = None
        
    def load_model(self, device: str = "cuda" if torch.cuda.is_available() else "cpu"):
        """Load Qwen2.5-VL model"""
        print(f"Loading {self.model_name}...")
        
        # Load processor
        self.processor = AutoProcessor.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )
        
        # Load model with 4-bit quantization if on GPU
        if device == "cuda":
            self.model = Qwen2VLForConditionalGeneration.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16,
                device_map="auto",
                load_in_4bit=True,
                trust_remote_code=True
            )
        else:
            self.model = Qwen2VLForConditionalGeneration.from_pretrained(
                self.model_name,
                torch_dtype=torch.float32,
                device_map="cpu",
                trust_remote_code=True
            )
        
        print(f"✓ Model loaded on {device}")
        return self
    
    def generate_response(self, prompt: str, image_path: str, max_length: int = 1024):
        """Generate response from VLM"""
        from qwen_vl_utils import process_vision_info
        
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image_path},
                    {"type": "text", "text": prompt}
                ]
            }
        ]
        
        # Prepare inputs
        text = self.processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        
        image_inputs, video_inputs = process_vision_info(messages)
        
        inputs = self.processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt"
        )
        
        inputs = inputs.to(self.model.device)
        
        # Generate
        with torch.no_grad():
            generated_ids = self.model.generate(
                **inputs,
                max_new_tokens=max_length
            )
        
        # Decode
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        
        output_text = self.processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )
        
        return output_text[0]

# Test script
if __name__ == "__main__":
    loader = VLMLoader()
    loader.load_model()
    print("✓ VLM loaded successfully")
