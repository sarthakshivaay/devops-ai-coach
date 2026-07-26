"""
DevOps AI Coach - Groq LLM Client
Handles all communication with Groq API
"""
import sys
from pathlib import Path
from typing import Optional

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from groq import Groq
except ImportError:
    Groq = None

from config.settings import settings
import logging

logger = logging.getLogger(__name__)

class GroqLLMClient:
    """Groq LLM client wrapper"""
    
    def __init__(self):
        """Initialize Groq client"""
        api_key = settings.groq_api_key
        
        if not api_key or api_key == "PLACEHOLDER_GET_FROM_GROQ":
            logger.warning("⚠️  GROQ_API_KEY not set. LLM disabled.")
            self.client = None
            return
        
        if Groq is None:
            logger.warning("⚠️  Groq package not installed. LLM disabled.")
            self.client = None
            return
        
        self.client = Groq(api_key=api_key)
        self.model = settings.groq_model
        self.max_tokens = settings.groq_max_tokens
        self.timeout = settings.groq_timeout
        
        logger.info(f"✓ Groq client initialized: model={self.model}")
    
    def is_available(self) -> bool:
        """Check if LLM is available"""
        return self.client is not None
    
    def ask(self, message: str, system_prompt: Optional[str] = None) -> str:
        """Ask Groq a question"""
        if not self.is_available():
            return "LLM service not configured. Set GROQ_API_KEY."
        
        try:
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": message})
            
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=0.2,
            )
            
            response = completion.choices[0].message.content
            return response
        
        except Exception as e:
            logger.error(f"Error calling Groq API: {e}")
            return f"Error: {str(e)}"
