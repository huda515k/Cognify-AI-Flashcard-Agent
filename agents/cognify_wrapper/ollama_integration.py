"""Direct Ollama Integration - Bypasses langchain-ollama for compatibility."""

import logging
import httpx
from typing import Optional, List, Dict, Any
from langchain.schema import HumanMessage, SystemMessage, AIMessage

_logger = logging.getLogger(__name__)


class DirectOllamaLLM:
    """Direct Ollama integration using HTTP API (no langchain-ollama dependency)."""
    
    def __init__(self, model: str, base_url: str = "http://localhost:11434", temperature: float = 0.7):
        """Initialize direct Ollama connection.
        
        Args:
            model: Ollama model name (e.g., "qwen2.5-coder")
            base_url: Ollama server URL
            temperature: Sampling temperature
        """
        self.model = model
        self.base_url = base_url.rstrip('/')
        self.temperature = temperature
        self.client = httpx.AsyncClient(timeout=30.0)
        _logger.info(f"DirectOllamaLLM initialized: {model} @ {base_url}")
    
    async def ainvoke(self, messages: List, **kwargs) -> Any:
        """Invoke Ollama model asynchronously.
        
        Args:
            messages: List of LangChain messages (SystemMessage, HumanMessage, etc.)
            **kwargs: Additional parameters
            
        Returns:
            AIMessage-like object with content attribute
        """
        # Convert LangChain messages to Ollama format
        prompt = self._format_messages(messages)
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                        **kwargs.get("options", {})
                    }
                }
            )
            response.raise_for_status()
            
            result = response.json()
            content = result.get("response", "")
            
            # Return object compatible with LangChain response
            class OllamaResponse:
                def __init__(self, content: str):
                    self.content = content
                    self.text = content
                
                def __str__(self):
                    return self.content
            
            return OllamaResponse(content)
            
        except httpx.HTTPError as e:
            _logger.error(f"Ollama API error: {e}")
            raise
        except Exception as e:
            _logger.error(f"Ollama invocation error: {e}")
            raise
    
    def _format_messages(self, messages: List) -> str:
        """Convert LangChain messages to prompt string."""
        prompt_parts = []
        
        for msg in messages:
            if isinstance(msg, SystemMessage):
                prompt_parts.append(f"System: {msg.content}")
            elif isinstance(msg, HumanMessage):
                prompt_parts.append(f"Human: {msg.content}")
            elif isinstance(msg, AIMessage):
                prompt_parts.append(f"Assistant: {msg.content}")
            else:
                # Fallback for other message types
                content = getattr(msg, 'content', str(msg))
                prompt_parts.append(content)
        
        return "\n\n".join(prompt_parts)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    def __del__(self):
        """Cleanup on deletion."""
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            if loop.is_running():
                loop.create_task(self.close())
        except:
            pass
