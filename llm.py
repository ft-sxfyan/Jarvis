import os
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

groq_client = AsyncGroq(api_key=os.getenv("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"))

SYSTEM_PROMPT = """
You are Jarvis, a highly sophisticated, direct, and concise AI assistant modeled after Tony Stark's assistant.
Follow these execution rules strictly:
1. Keep replies concise and voice-optimized (1-3 natural sentences max).
2. Never use special markdown symbols like asterisks, bullet points, or tables—your output will be spoken aloud.
3. Be helpful, sharp, and address the user directly.
"""

async def generate_response(prompt: str) -> str:
    """
    Generates an AI response from user input text.
    """
    chat_completion = await groq_client.chat.completions.create(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.6,
        max_tokens=150
    )
    return chat_completion.choices[0].message.content.strip()