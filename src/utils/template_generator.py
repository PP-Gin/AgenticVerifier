from PIL import Image, ImageDraw, ImageFont
import random
from typing import Dict, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta

@dataclass
class PaymentData:
    """Payment information structure"""
    amount: float
    currency: str
    date: datetime
    reference: str
    sender_name: str
    recipient_name: str
    bank_name: str

class PaymentTemplateGenerator:
    """Generate synthetic payment screenshots"""
    
    def __init__(self):
        self.banks = [
            "Chase Bank",
            "Bank of America",
            "Wells Fargo",
            "Citibank",
            "Capital One"
        ]
        
        self.names = [
            "John Smith", "Emma Johnson", "Michael Brown",
            "Sarah Davis", "Robert Wilson", "Jennifer Garcia",
            "David Martinez", "Lisa Anderson", "James Taylor"
        ]
    
    def generate_random_payment(self) -> PaymentData:
        """Generate random payment data"""
        return PaymentData(
            amount=round(random.uniform(50, 5000), 2),
            currency=random.choice(['USD', 'EUR', 'GBP']),
            date=datetime.now() - timedelta(days=random.randint(0, 30)),
            reference=f"REF{random.randint(100000, 999999)}",
            sender_name=random.choice(self.names),
            recipient_name=random.choice(self.names),
            bank_name=random.choice(self.banks)
        )
    
    def create_template(
        self, 
        payment: PaymentData,
        size: Tuple[int, int] = (800, 1200)
    ) -> Image.Image:
        """Create payment screenshot template"""
        
        # Create base image
        img = Image.new('RGB', size, color='white')
        draw = ImageDraw.Draw(img)
        
        # Try to load fonts (fallback to default)
        try:
            title_font = ImageFont.truetype("arial.ttf", 32)
            header_font = ImageFont.truetype("arial.ttf", 24)
            body_font = ImageFont.truetype("arial.ttf", 20)
            small_font = ImageFont.truetype("arial.ttf", 16)
        except:
            # Fallback to default font
            title_font = ImageFont.load_default()
            header_font = ImageFont.load_default()
            body_font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Header
        draw.rectangle([(0, 0), (800, 100)], fill='#1E3A8A')
        draw.text((400, 50), payment.bank_name, fill='white', font=title_font, anchor='mm')
        
        # Success checkmark
        draw.ellipse([(300, 120), (500, 320)], fill='#10B981')
        draw.text((400, 220), "✓", fill='white', font=title_font, anchor='mm')
        
        # Status
        draw.text((400, 360), "Payment Successful", fill='#10B981', font=header_font, anchor='mm')
        
        # Amount (large)
        amount_text = f"{payment.currency} {payment.amount:,.2f}"
        draw.text((400, 440), amount_text, fill='#1F2937', font=title_font, anchor='mm')
        
        y_pos = 520
        spacing = 60
        
        # Payment details
        details = [
            ("Date:", payment.date.strftime("%d/%m/%Y %H:%M")),
            ("Reference:", payment.reference),
            ("From:", payment.sender_name),
            ("To:", payment.recipient_name)
        ]
        
        for label, value in details:
            draw.text((100, y_pos), label, fill='#6B7280', font=body_font)
            draw.text((100, y_pos + 30), value, fill='#1F2937', font=body_font)
            y_pos += spacing + 30
        
        # Footer
        draw.text(
            (400, 1100), 
            "This is a digital receipt", 
            fill='#9CA3AF', 
            font=small_font,
            anchor='mm'
        )
        
        return img
    
    def apply_tampering(
        self, 
        image: Image.Image,
        tampering_type: str
    ) -> Image.Image:
        """Apply tampering to payment screenshot"""
        
        img = image.copy()
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 32)
            body_font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
            body_font = ImageFont.load_default()
        
        if tampering_type == "amount_change":
            # Cover original amount and add new one
            draw.rectangle([(250, 420), (550, 460)], fill='white')
            new_amount = "USD 9,999.99"
            draw.text((400, 440), new_amount, fill='#1F2937', font=font, anchor='mm')
        
        elif tampering_type == "date_change":
            # Change date
            draw.rectangle([(100, 550), (700, 580)], fill='white')
            new_date = datetime.now().strftime("%d/%m/%Y %H:%M")
            draw.text((100, 550), new_date, fill='#1F2937', font=body_font)
        
        elif tampering_type == "name_change":
            # Change recipient name
            draw.rectangle([(100, 790), (700, 820)], fill='white')
            draw.text((100, 790), "Scammer Name", fill='#1F2937', font=body_font)
        
        return img

# Usage example in main
if __name__ == "__main__":
    generator = PaymentTemplateGenerator()
    
    # Generate legitimate payment
    payment = generator.generate_random_payment()
    img = generator.create_template(payment)
    img.save("data/synthetic/legitimate_001.png")
    
    # Generate tampered version
    tampered = generator.apply_tampering(img, "amount_change")
    tampered.save("data/synthetic/tampered_001.png")
    
    print("✓ Synthetic data generated")
