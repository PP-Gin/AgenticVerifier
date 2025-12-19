from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class ToolType(Enum):
    """Available tool types"""
    OCR = "extract_text"
    TAMPERING = "detect_tampering"
    TEMPLATE = "check_template"
    CONSISTENCY = "verify_consistency"

@dataclass
class AgentStep:
    """Single agent reasoning step"""
    step_number: int
    tool_used: ToolType
    observation: Dict[str, Any]
    reasoning: str
    
@dataclass
class AgentResult:
    """Final agent result"""
    is_fraudulent: bool
    confidence: float
    fraud_indicators: List[str]
    reasoning_chain: List[AgentStep]
    final_explanation: str

class BaseAgent:
    """Base class for fraud detection agent"""
    
    def __init__(self, tools: Dict[str, Any], vlm_model):
        self.tools = tools
        self.vlm = vlm_model
        self.max_iterations = 5
        
    def run(self, image_path: str) -> AgentResult:
        """Execute agent workflow"""
        raise NotImplementedError
        
    def _format_tool_results(self, results: Dict) -> str:
        """Format tool results for VLM"""
        formatted = []
        
        for tool_name, result in results.items():
            formatted.append(f"## {tool_name} Results:")
            formatted.append(str(result))
            formatted.append("")
        
        return "\n".join(formatted)
