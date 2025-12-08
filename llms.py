import openai
import anthropic
import httpx
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class LLMManager:
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key="OPENAI_API_KEY")
        self.anthropic_client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        self.grok_api_key = os.getenv('GROK_API_KEY')
        
    async def openai_chat(self, messages: List[Dict[str, str]], model: str = "gpt-4o-mini") -> str:
        try:
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=1000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"OpenAI Error: {str(e)}"
    
    async def anthropic_chat(self, messages: List[Dict[str, str]], model: str = "claude-3-5-sonnet-20241022") -> str:
        try:
            # Convert messages to Anthropic format
            system_message = ""
            user_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    user_messages.append(msg)
            
            response = self.anthropic_client.messages.create(
                model=model,
                max_tokens=1000,
                temperature=0.7,
                system=system_message,
                messages=user_messages
            )
            return response.content[0].text
        except Exception as e:
            return f"Anthropic Error: {str(e)}"
    
    async def grok_chat(self, messages: List[Dict[str, str]], model: str = "grok-beta") -> str:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.x.ai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.grok_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "messages": messages,
                        "model": model,
                        "max_tokens": 1000,
                        "temperature": 0.7
                    }
                )
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Grok Error: {str(e)}"
    
    def format_discord_messages(self, discord_messages: List) -> List[Dict[str, str]]:
        formatted_messages = []
        for msg in discord_messages:
            if msg.author.bot:
                continue
            formatted_messages.append({
                "role": "user",
                "content": f"{msg.author.display_name}: {msg.content}"
            })
        return formatted_messages