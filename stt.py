import os
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

groq_client = AsyncGroq(api_key=os.getenv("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"))

async def transcribe_audio(file_path: str) -> str:
    """
    Transcribes an incoming audio file to text using Groq Whisper model.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found at {file_path}")

    with open(file_path, "rb") as file:
        transcription = await groq_client.audio.transcriptions.create(
            file=(os.path.basename(file_path), file.read()),
            model="whisper-large-v3",
            response_format="text",
            language="en"
        )
    return str(transcription).strip()