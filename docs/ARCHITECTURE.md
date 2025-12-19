# System Architecture

## Overview

The Agentic Payment Proof Verifier uses a **ReAct-style agent architecture** that orchestrates multiple specialized tools to analyze payment screenshots for fraud.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                     │
│  (CLI, Gradio Web App, REST API - future)                   │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   Main Pipeline (main.py)                    │
│  - Initialization                                            │
│  - Result formatting                                         │
│  - Error handling                                            │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│              Fraud Detection Agent (fraud_agent.py)          │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  ReAct Loop:                                        │    │
│  │  1. Thought → 2. Action → 3. Observation → Repeat  │    │
│  └─────────────────────────────────────────────────────┘    │
│  - Step 1: Extract text                                     │
│  - Step 2: Detect tampering                                 │
│  - Step 3: Check templates                                  │
│  - Step 4: Verify consistency                               │
│  - Step 5: Generate explanation                             │
└─────────────┬──────────┬──────────┬──────────┬──────────────┘
              │          │          │          │
       ┌──────▼───┐ ┌───▼────┐ ┌──▼─────┐ ┌──▼──────────┐
       │   OCR    │ │Tampering│ │Template│ │ Consistency │
       │   Tool   │ │Detector │ │Matcher │ │  Checker    │
       └──────────┘ └─────────┘ └────────┘ └─────────────┘
```

## Component Details

### 1. Fraud Detection Agent

**File:** `src/agents/fraud_agent.py`

**Purpose:** Orchestrates tool execution using ReAct-style reasoning

**Key Methods:**
- `run(image_path)`: Main execution loop
- `_step_extract_text()`: OCR extraction step
- `_step_detect_tampering()`: Tampering detection step
- `_step_check_template()`: Template matching step
- `_step_verify_consistency()`: Consistency checking step
- `_generate_final_explanation()`: VLM-powered final analysis

**Decision Logic:**
```python
if tampering_confidence > threshold:
    fraud_indicators.append("Image tampering detected")

if template_similarity < threshold:
    fraud_indicators.append("Layout mismatch")

if high_severity_issues > 0:
    fraud_indicators.append("Consistency issues")

is_fraudulent = len(fraud_indicators) >= 2
```

### 2. OCR Tool

**File:** `src/tools/ocr_tool.py`

**Technology:** EasyOCR

**Capabilities:**
- Multi-language text extraction
- Bounding box detection
- Confidence scores
- Structured data extraction

**Output:**
```python
{
    "raw_text": ["Chase Bank", "USD 500.00", ...],
    "structured_data": {
        "amount": "USD 500.00",
        "date": "12/19/2025",
        "reference": "REF123456",
        "sender": "John Doe",
        "recipient": "Jane Smith"
    }
}
```

### 3. Tampering Detector

**File:** `src/tools/tampering_detector.py`

**Technology:** TruFor (optional, falls back to mock mode)

**Detection Methods:**
- Noise inconsistency analysis
- JPEG artifact detection
- Copy-move detection
- Splicing detection

**Output:**
```python
{
    "confidence": 0.72,
    "is_tampered": True,
    "tampered_regions": [
        {"bbox": (100, 200, 300, 250), "area": 10000}
    ]
}
```

### 4. Template Matcher

**File:** `src/tools/template_matcher.py`

**Technology:** CLIP + FAISS (optional, falls back to mock mode)

**Process:**
1. Extract CLIP embeddings from query image
2. Search FAISS index of legitimate templates
3. Return top-k matches with similarity scores

**Output:**
```python
{
    "matches": [
        {
            "template_id": "chase_bank_v1",
            "similarity": 0.89,
            "template_path": "templates/chase.png"
        }
    ],
    "matches_template": True
}
```

### 5. Consistency Checker

**File:** `src/tools/consistency_checker.py`

**Technology:** Rule-based validation

**Checks:**
- Amount format validity
- Date format and logic (not in future)
- Reference number format
- Sender/recipient relationships

**Output:**
```python
{
    "issues": [
        {
            "field": "date",
            "type": "future_date",
            "description": "Date is in the future",
            "severity": "high"
        }
    ],
    "severity_breakdown": {
        "high": 1,
        "medium": 0,
        "low": 0
    }
}
```

### 6. VLM Loader

**File:** `src/models/vlm_loader.py`

**Model:** Qwen2-VL-2B-Instruct

**Purpose:** 
- Final explanation generation
- Document understanding
- Contextual reasoning

**Features:**
- 4-bit quantization for efficiency
- Vision-language multimodal processing
- Structured prompt engineering

## Data Flow

```
Input Image
    │
    ├──> OCR Tool ──────> Extracted Text & Data
    │
    ├──> Tampering ─────> Manipulation Confidence
    │    Detector
    │
    ├──> Template ──────> Layout Similarity
    │    Matcher
    │
    └──> Consistency ───> Validation Issues
         Checker
            │
            └──> All Results ──> Agent Decision Engine
                                       │
                                       ├──> is_fraudulent (bool)
                                       ├──> confidence (float)
                                       ├──> fraud_indicators (list)
                                       ├──> reasoning_chain (list)
                                       └──> explanation (string)
```

## Design Patterns

### 1. Strategy Pattern

Each tool implements a common interface:
```python
class Tool:
    def process(self, input) -> Result:
        pass
```

### 2. Pipeline Pattern

Agent executes tools in sequence, passing results forward:
```python
text_data = ocr.extract()
tampering = detector.check(image)
template = matcher.compare(image)
consistency = checker.validate(text_data)
```

### 3. Fallback Pattern

Tools gracefully degrade when dependencies are unavailable:
```python
if CLIP_AVAILABLE:
    # Use real CLIP
else:
    # Use mock embeddings
```

## Performance Considerations

### Memory Usage

- **VLM (4-bit):** ~2GB VRAM
- **CLIP:** ~500MB VRAM
- **TruFor:** ~1GB VRAM
- **Total:** ~4GB VRAM recommended

### Inference Time

Without VLM:
- OCR: ~1-2s
- Tampering: ~2-3s
- Template: ~0.5s
- Consistency: ~0.1s
- **Total: ~4-6s per image**

With VLM:
- Add 3-5s for explanation generation
- **Total: ~7-11s per image**

### Optimization Strategies

1. **Batch Processing:** Reuse loaded models
2. **Skip VLM:** Use fallback explanations
3. **GPU Acceleration:** Enable CUDA
4. **Caching:** Store template embeddings
5. **Async Processing:** Future improvement

## Extensibility

### Adding New Tools

1. Create tool class in `src/tools/`
2. Implement required interface
3. Add to agent's tool registry
4. Update reasoning chain

Example:
```python
class MetadataExtractor:
    def extract_exif(self, image_path):
        # Extract EXIF data
        pass

# In fraud_agent.py:
tools['metadata'] = MetadataExtractor()
```

### Adding New Checks

Add validation rules to `ConsistencyChecker`:
```python
def _check_bank_routing(self, data):
    # Validate routing number format
    pass
```

## Security Considerations

- Input validation on all file uploads
- Sandboxed execution environment recommended
- Rate limiting for API deployment
- Secure storage of templates
- No sensitive data logging

## Future Architecture Enhancements

1. **Microservices:** Split into separate services
2. **Message Queue:** Async job processing
3. **Database:** Store analysis history
4. **API Gateway:** RESTful API with authentication
5. **Model Serving:** Separate model inference service
6. **Monitoring:** Prometheus + Grafana
7. **A/B Testing:** Compare detection strategies
