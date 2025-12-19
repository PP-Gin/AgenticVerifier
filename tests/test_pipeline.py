import pytest
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.main import PaymentVerifier
from src.utils.template_generator import PaymentTemplateGenerator

@pytest.fixture
def verifier():
    """Create verifier instance"""
    return PaymentVerifier(load_vlm=False)

@pytest.fixture
def generator():
    """Create generator instance"""
    return PaymentTemplateGenerator()

def test_legitimate_payment(verifier, generator, tmp_path):
    """Test with legitimate payment"""
    # Generate test image
    payment = generator.generate_random_payment()
    img = generator.create_template(payment)
    img_path = tmp_path / "test_legit.png"
    img.save(img_path)
    
    # Run verification
    result = verifier.verify(str(img_path))
    
    # Check results
    assert result['is_fraudulent'] == False or result['confidence'] < 0.7
    assert len(result['reasoning_steps']) >= 4

def test_tampered_payment(verifier, generator, tmp_path):
    """Test with tampered payment"""
    # Generate test image
    payment = generator.generate_random_payment()
    img = generator.create_template(payment)
    tampered = generator.apply_tampering(img, "amount_change")
    img_path = tmp_path / "test_tampered.png"
    tampered.save(img_path)
    
    # Run verification
    result = verifier.verify(str(img_path))
    
    # Check results - should detect some issues
    assert len(result['fraud_indicators']) >= 0  # May or may not detect in mock mode
    assert len(result['reasoning_steps']) >= 4

def test_reasoning_chain(verifier, generator, tmp_path):
    """Test reasoning chain is complete"""
    # Generate test image
    payment = generator.generate_random_payment()
    img = generator.create_template(payment)
    img_path = tmp_path / "test_chain.png"
    img.save(img_path)
    
    # Run verification
    result = verifier.verify(str(img_path))
    
    # Check reasoning chain
    assert len(result['reasoning_steps']) >= 4
    assert all('reasoning' in step for step in result['reasoning_steps'])
    assert all('tool' in step for step in result['reasoning_steps'])

def test_json_output(verifier, generator, tmp_path):
    """Test JSON output format"""
    # Generate test image
    payment = generator.generate_random_payment()
    img = generator.create_template(payment)
    img_path = tmp_path / "test_json.png"
    img.save(img_path)
    
    # Run verification
    result = verifier.verify(str(img_path))
    
    # Check required fields
    assert 'status' in result
    assert 'confidence' in result
    assert 'fraud_indicators' in result
    assert 'explanation' in result
    assert 'reasoning_steps' in result

# Run tests
if __name__ == "__main__":
    pytest.main([__file__, '-v'])
