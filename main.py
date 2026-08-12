import os
import aiofiles
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from stt import transcribe_audio
from llm import generate_response
from tts import create_audio_response

app = FastAPI(
    title="Jarvis Assistant Core Engine",
    version="1.0.0",
    description="Asynchronous voice orchestration backend for Jarvis iOS client."
)

@app.get("/")
def read_root():
    return {"message": "Server is running smoothly!"}

# Enable CORS for mobile application connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def cleanup_file(path: str):
    """Background task to remove temporary audio files after response streaming."""
    if os.path.exists(path):
        try:
            os.remove(path)
        except Exception as e:
            print(f"Error removing temp file {path}: {e}")

@app.get("/health")
async def health_check():
    return {"status": "online", "system": "Jarvis Backend Active"}

@app.post("/process-voice")
async def process_voice(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename.endswith(('.wav', '.mp3', '.m4a', '.ogg', '.webm', '.caf')):
        raise HTTPException(status_code=400, detail="Invalid audio format.")

    temp_input_path = f"input_{file.filename}"
    
    try:
        # Save received stream to temp file
        async with aiofiles.open(temp_input_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)

        # Pipeline execution
        user_text = await transcribe_audio(temp_input_path)
        if not user_text:
            raise HTTPException(status_code=400, detail="Could not transcribe audio.")

        jarvis_reply = await generate_response(user_text)
        output_audio_path = await create_audio_response(jarvis_reply)

        # Schedule temp files cleanup after sending response
        background_tasks.add_task(cleanup_file, temp_input_path)
        background_tasks.add_task(cleanup_file, output_audio_path)

        return FileResponse(
            path=output_audio_path,
            media_type="audio/mpeg",
            headers={
                "X-User-Transcript": user_text,
                "X-Jarvis-Response": jarvis_reply.encode('ascii', 'ignore').decode('ascii')
            }
        )

    except Exception as e:
        if os.path.exists(temp_input_path):
            os.remove(temp_input_path)
        raise HTTPException(status_code=500, detail=str(e))