"""
Local LLM backend configuration.
"""

import requests
from typing import Any, Dict, Optional
from .base import LLMBackend


class llm_local(LLMBackend):
    """
    Local LLM backend configuration.
    Stores the URL of a local LLM service (e.g., LM Studio).
    """
    def __init__(self, url: str, model: str = None):
        """
        Initialize local LLM backend.
        
        Args:
            url (str): The URL of the local LLM service endpoint.
            model (str): The model name to use with the local LLM service.
        """
        self.url = url
        self.model = model
    
    def get_type(self) -> str:
        return "local"
    
    def call(
    self,
    user_msg: str,
    context: Optional[str] = None,
    endpoint: str = "/v1/responses",
    timeout: int = 120,
    **kwargs
    ) -> Dict[str, Any]:

        full_url = self.url.rstrip("/") + endpoint

        # LM Studio espera texto plano
        prompt = ""
        if context:
            prompt += f"{context.strip()}\n\n"
        prompt += user_msg.strip()

        payload = {
            "model": self.model,
            "input": prompt,   # 🔴 STRING, não lista
        }

        payload.update(kwargs)

        try:
            response = requests.post(full_url, json=payload, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to call local LLM at {full_url}: {e}")
            return {"error": str(e)}
