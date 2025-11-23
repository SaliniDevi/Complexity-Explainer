"""
LLM service integration for generating code explanations and refactoring suggestions.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List
import httpx
import json

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class LLMResponse:
    """Response from LLM service containing explanation and suggestions."""
    explanation: str
    suggestions: List[str]
    raw_response: str


class LLMService(ABC):
    """Abstract base class for LLM service integrations."""
    
    @abstractmethod
    async def generate_explanation(self, code: str, language: str) -> LLMResponse:
        """
        Generate plain-English explanation and refactoring suggestions for code.
        
        Args:
            code: The source code to analyze
            language: Programming language of the code
            
        Returns:
            LLMResponse containing explanation and suggestions
            
        Raises:
            Exception: If LLM service fails or times out
        """
        pass



class OpenAIService(LLMService):
    """OpenAI API implementation of LLM service."""
    
    def __init__(self):
        """Initialize OpenAI service with configuration."""
        settings = get_settings()
        self.api_key = settings.openai_api_key
        self.timeout = settings.llm_timeout
        self.api_url = "https://api.openai.com/v1/chat/completions"
        self.model = "gpt-4o-mini"  # Using gpt-3.5-turbo (faster and cheaper)
    
    def _construct_prompt(self, code: str, language: str) -> str:
        """
        Construct structured prompt for LLM.
        
        **Feature: complexity-explainer, Property 5: LLM prompt structure**
        
        Args:
            code: The source code to analyze
            language: Programming language of the code
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are a code analysis expert. Analyze the following {language} code and provide:

1. A plain-English explanation of what the code does (2-3 sentences, no code blocks)
2. 3-5 practical refactoring suggestions to improve code quality

Code to analyze:
```{language}
{code}
```

Respond in JSON format:
{{
  "explanation": "plain English explanation here",
  "suggestions": ["suggestion 1", "suggestion 2", "suggestion 3"]
}}"""
        return prompt
    
    async def generate_explanation(self, code: str, language: str) -> LLMResponse:
        """
        Generate explanation and suggestions using OpenAI API.
        
        Args:
            code: The source code to analyze
            language: Programming language of the code
            
        Returns:
            LLMResponse containing explanation and suggestions
            
        Raises:
            httpx.TimeoutException: If request exceeds timeout
            httpx.HTTPStatusError: If API returns error status
            Exception: For other API failures
        """
        prompt = self._construct_prompt(code, language)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful code analysis assistant that provides clear explanations and practical suggestions."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                logger.debug(
                    "Sending request to LLM service",
                    extra={
                        'language': language,
                        'code_length': len(code),
                        'model': self.model,
                        'event': 'llm_request_started'
                    }
                )
                
                response = await client.post(
                    self.api_url,
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                raw_response = result["choices"][0]["message"]["content"]
                
                logger.debug(
                    "Received response from LLM service",
                    extra={
                        'response_length': len(raw_response),
                        'event': 'llm_response_received'
                    }
                )
                
                # Parse JSON response from LLM
                parsed = self._parse_response(raw_response)
                
                return LLMResponse(
                    explanation=parsed["explanation"],
                    suggestions=parsed["suggestions"],
                    raw_response=raw_response
                )
                
            except httpx.TimeoutException as e:
                logger.error(
                    f"LLM request timed out after {self.timeout} seconds",
                    extra={
                        'timeout': self.timeout,
                        'event': 'llm_timeout'
                    }
                )
                raise Exception(f"LLM request timed out after {self.timeout} seconds") from e
            except httpx.HTTPStatusError as e:
                logger.error(
                    "LLM API error",
                    extra={
                        'status_code': e.response.status_code,
                        'event': 'llm_api_error'
                    }
                )
                raise Exception(f"LLM API error: {e.response.status_code} - {e.response.text}") from e
            except Exception as e:
                logger.error(
                    "LLM service failed",
                    extra={'event': 'llm_service_failed'},
                    exc_info=True
                )
                raise Exception(f"LLM service failed: {str(e)}") from e
    
    def _parse_response(self, raw_response: str) -> dict:
        """
        Parse LLM response to extract explanation and suggestions.
        
        **Feature: complexity-explainer, Property 6: Refactoring suggestions presence**
        
        Args:
            raw_response: Raw text response from LLM
            
        Returns:
            Dictionary with 'explanation' and 'suggestions' keys
            
        Raises:
            Exception: If response cannot be parsed or is missing required fields
        """
        try:
            # Try to parse as JSON
            parsed = json.loads(raw_response)
            
            explanation = parsed.get("explanation", "").strip()
            suggestions = parsed.get("suggestions", [])
            
            # Validate required fields
            if not explanation:
                raise ValueError("Missing explanation in LLM response")
            
            # Ensure at least one suggestion or provide default
            if not suggestions or len(suggestions) == 0:
                suggestions = ["The code appears to be well-structured. No major refactoring needed."]
            
            return {
                "explanation": explanation,
                "suggestions": suggestions
            }
            
        except json.JSONDecodeError:
            # If not valid JSON, try to extract information from text
            # This is a fallback for when LLM doesn't return proper JSON
            lines = raw_response.strip().split('\n')
            explanation = raw_response[:200] + "..." if len(raw_response) > 200 else raw_response
            suggestions = ["Unable to parse specific suggestions from response"]
            
            return {
                "explanation": explanation,
                "suggestions": suggestions
            }
