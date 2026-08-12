import edge_tts
import uuid
import os

# Microsoft Edge UK male voice (matches Jarvis persona closely)
VOICE = "en-GB-RyanNeural"

async def create_audio_response(text: str) -> str:
    """
    Converts text to speech and saves it as a temporary MP3 file.
    Returns path to the audio file.
    """
    filename = f"response_{uuid.uuid4().hex[:8]}.mp3"
    output_path = os.path.join("/tmp" if os.name != "nt" else ".", filename)

    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(output_path)
    
    return output_path