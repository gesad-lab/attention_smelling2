"""
OpenAI LLM backend configuration.
"""

import os
import requests
import json
from typing import Any, Dict, List, Optional, Union
from functools import lru_cache
from .base import LLMBackend


class openai_llm(LLMBackend):
    """
    OpenAI LLM backend configuration.
    Stores the API key needed to communicate with OpenAI services.
    """
    def __init__(self, api_key: str, model: str = "gpt-5.2"):
        """
        Initialize OpenAI backend.
        
        Args:
            api_key (str): The OpenAI API key for authentication.
        """
        self.api_key = api_key
        self.model = model
    
    def get_type(self) -> str:
        return "openai"
    
    def call(
        self,
        user_msg: str,
        context: Optional[str] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        logprobs: Optional[bool] = None,
        reasoning_effort: Optional[str] = None,
        frequency_penalty: Optional[float] = None,
        presence_penalty: Optional[float] = None,
        response_as_json: bool = True,
        timeout: int = 500,
        max_output_tokens: Optional[int] = None,
        max_output_tokens_cap: int = 8192,
    ) -> Union[Dict[str, Any], requests.Response]:
        """
        Call the OpenAI Responses API using the newest pattern.

        Args:
            user_msg: The user prompt to send to the model.
            context: Optional high-level instructions / system context.
            model: Model name (e.g., "gpt-5-mini").
            temperature: Sampling temperature.
            top_p: Nucleus sampling parameter.
            frequency_penalty: Frequency penalty for repeated tokens.
            presence_penalty: Presence penalty to encourage new topics.
            response_as_json: If True, return response.json(); otherwise return the raw requests.Response.
            timeout: HTTP request timeout in seconds.
            max_output_tokens: Desired max_output_tokens.
            max_output_tokens_cap: Upper safety cap for max_output_tokens.

        Returns:
            Parsed JSON dict (default) or the raw requests.Response.

        Raises:
            ValueError: If the API key is missing.
            requests.exceptions.HTTPError: If the HTTP request fails.
        """
        if os.environ.get("MOCK_OPENAI", "false").lower() == "true":
            return {
                "choices": [
                    {
                        "message": {
                            "content": "NO_SMELL"
                        }
                    }
                ],
                "model": self.model,
                "usage": {
                    "input_tokens": 10,
                    "output_tokens": 5
                }
            }

        responses_url = "https://api.openai.com/v1/responses"

        def _get_openai_api_key() -> str:
            """Return the OpenAI API key from AS_OPENAI_API_TOKEN or instance."""
            api_key = os.environ.get("AS_OPENAI_API_TOKEN", "")
            if not api_key:
                api_key = self.api_key
            if not api_key:
                raise ValueError(
                    "API key not found. Please set the 'AS_OPENAI_API_TOKEN' "
                    "environment variable or provide api_key to openai_llm."
                )
            return api_key

        def _build_headers(api_key: str) -> Dict[str, str]:
            """Build HTTP headers for OpenAI requests."""
            headers: Dict[str, str] = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            headers.setdefault("User-Agent", "attention-smelling/1.0")
            return headers

        def _build_input_messages(
            user_msg: str,
            context: Optional[str] = None,
        ) -> List[Dict[str, str]]:
            """Build the input messages list for the Responses API."""
            messages: List[Dict[str, str]] = []
            if context is not None:
                messages.append({"role": "system", "content": context})
            messages.append({"role": "user", "content": user_msg})
            return messages

        def _estimate_number_of_tokens(messages: List[Dict[str, str]]) -> int:
            """Estimates the number of tokens for the given messages."""
            total_chars = 0
            for msg in messages:
                total_chars += len(msg["content"])
            estimated_tokens = total_chars * 0.25
            considered_max_tokens = int(estimated_tokens * 1.5)
            return min(considered_max_tokens, 16384)

        def _compute_max_output_tokens(
            messages: List[Dict[str, str]],
            max_output_tokens: Optional[int],
            max_cap: int,
        ) -> int:
            """Compute max_output_tokens with a safety cap."""
            if max_output_tokens is not None:
                return min(max_output_tokens, max_cap)
            estimated = _estimate_number_of_tokens(messages)
            return min(estimated, max_cap)

        api_key = _get_openai_api_key()
        headers = _build_headers(api_key)
        input_messages = _build_input_messages(user_msg=user_msg, context=context)
        effective_max_output_tokens = _compute_max_output_tokens(
            messages=input_messages,
            max_output_tokens=max_output_tokens,
            max_cap=max_output_tokens_cap,
        )

        payload: Dict[str, Any] = {
            "model": self.model,
            "input": input_messages,
            "max_output_tokens": effective_max_output_tokens,
        }

        if temperature is not None:
            payload["temperature"] = temperature
        
        if top_p is not None:
                payload["top_p"] = top_p

        if self.model == "gpt-5.2":
            if reasoning_effort is not None:
                payload["reasoning"] = {"effort": reasoning_effort}

            # Logprobs
            if logprobs is not None:
                payload["logprobs"] = logprobs

        elif self.model == "gpt-4-mini":
            if frequency_penalty is not None:
                payload["frequency_penalty"] = frequency_penalty
            if presence_penalty is not None:
                payload["presence_penalty"] = presence_penalty
        
        if response_as_json:
            classification_schema = {
                "type": "object",
                "properties": {
                    "classification": {
                        "type": "string",
                        "enum": ["True", "False"],
                        "description": "Whether the code smell is present"
                    }
                },
                "required": ["classification"],
                "additionalProperties": False
            }
            payload["text"] = {
                "verbosity": "low",
                "format": {
                    "type": "json_schema",
                    "name": "code_smell_classification",
                    "strict": True,
                    "schema": classification_schema
                }
            }
        else:
            payload["text"] = {"verbosity": "low"}

        response = requests.post(
            responses_url,
            headers=headers,
            json=payload,
            timeout=timeout,
        )
        
        if not response.ok:
            print(f"\n[ERRO] API retornou erro {response.status_code}")
            print(f"URL: {responses_url}")
            print(f"Payload enviado: {json.dumps(payload, indent=2)}")
            try:
                error_details = response.json()
                print(f"Detalhes do erro: {json.dumps(error_details, indent=2)}")
            except:
                print(f"Resposta: {response.text}")
        
        response.raise_for_status()
        return response.json() if response_as_json else response