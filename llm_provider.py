from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from config import settings
import httpx


class GroqLLM:
    """Groq LLM provider using OpenAI-compatible API"""

    def __init__(self):
        self.api_key = settings.groq_api_key
        self.api_url = settings.groq_api_url
        self.model = "llama-3.1-8b-instant"  # Current fast Groq model

    def get_llm(self, temperature=0.7):
        """Get LangChain LLM instance for Groq"""
        return ChatOpenAI(
            model=self.model,
            openai_api_key=self.api_key,
            openai_api_base=self.api_url,
            temperature=temperature,
        )
    
    async def chat_completion(self, messages, temperature=0.7):
        """Direct API call to Groq"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                },
                timeout=60.0,
            )
            response.raise_for_status()
            return response.json()

