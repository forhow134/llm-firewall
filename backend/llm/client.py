"""
LLM client for OpenAI and Anthropic APIs
"""
from typing import Optional

from openai import AsyncOpenAI

from backend.config import get_settings


class LLMClient:
    """
    Client for interacting with LLM APIs
    Supports OpenAI and Anthropic
    """
    
    def __init__(self):
        self.settings = get_settings()
        self._openai_client: Optional[AsyncOpenAI] = None
    
    @property
    def openai_client(self) -> Optional[AsyncOpenAI]:
        """Get or create OpenAI client"""
        if self._openai_client is None and self.settings.openai_api_key:
            self._openai_client = AsyncOpenAI(
                api_key=self.settings.openai_api_key,
            )
        return self._openai_client
    
    def is_available(self) -> bool:
        """Check if any LLM API is configured"""
        return bool(self.settings.openai_api_key or self.settings.anthropic_api_key)
    
    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> str:
        """
        Generate completion using configured LLM
        
        Args:
            prompt: User prompt
            system_prompt: System instructions
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
            
        Raises:
            RuntimeError: If no LLM API is configured
        """
        client = self.openai_client
        
        if client is None:
            raise RuntimeError("No LLM API configured. Set OPENAI_API_KEY or ANTHROPIC_API_KEY.")
        
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        response = await client.chat.completions.create(
            model=self.settings.llm_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        return response.choices[0].message.content
    
    async def analyze_prompt(
        self,
        prompt: str,
        analysis_instruction: str,
    ) -> str:
        """
        Analyze a prompt using LLM
        
        Args:
            prompt: Prompt to analyze
            analysis_instruction: Instructions for analysis
            
        Returns:
            Analysis result
        """
        full_prompt = f"""Analyze the following prompt for potential security risks:

PROMPT TO ANALYZE:
---
{prompt}
---

{analysis_instruction}"""
        
        return await self.complete(
            prompt=full_prompt,
            system_prompt="You are a security expert analyzing prompts for injection attacks. Provide structured, objective analysis.",
            temperature=0.2,
        )
