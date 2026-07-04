import json
from abc import ABC, abstractmethod

import httpx

from app.core.config import Settings, get_settings


class AIProvider(ABC):
    @abstractmethod
    async def complete(self, system: str, prompt: str) -> str:
        raise NotImplementedError


class MockProvider(AIProvider):
    async def complete(self, system: str, prompt: str) -> str:
        return json.dumps(
            {
                "summary": "Experienced candidate with relevant delivery history, strong collaboration signals, and measurable project impact.",
                "strengths": ["Clear technical breadth", "Product-minded delivery", "Cross-functional communication"],
                "weaknesses": ["Add more quantified outcomes", "Clarify leadership scope"],
                "recommendation": "Proceed to structured screening interview.",
            }
        )


class OpenAIProvider(AIProvider):
    def __init__(self, settings: Settings):
        from openai import AsyncOpenAI

        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    async def complete(self, system: str, prompt: str) -> str:
        result = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return result.choices[0].message.content or ""


class GeminiProvider(AIProvider):
    def __init__(self, settings: Settings):
        import google.generativeai as genai

        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)

    async def complete(self, system: str, prompt: str) -> str:
        response = await self.model.generate_content_async(f"{system}\n\n{prompt}")
        return response.text


class OllamaProvider(AIProvider):
    def __init__(self, settings: Settings):
        self.settings = settings

    async def complete(self, system: str, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                f"{self.settings.ollama_base_url}/api/generate",
                json={"model": self.settings.ollama_model, "prompt": f"{system}\n\n{prompt}", "stream": False},
            )
            response.raise_for_status()
            return response.json()["response"]


def get_ai_provider() -> AIProvider:
    settings = get_settings()
    if settings.ai_provider == "openai" and settings.openai_api_key:
        return OpenAIProvider(settings)
    if settings.ai_provider == "gemini" and settings.gemini_api_key:
        return GeminiProvider(settings)
    if settings.ai_provider == "ollama":
        return OllamaProvider(settings)
    return MockProvider()
