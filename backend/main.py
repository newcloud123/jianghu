import os
import uuid
import json
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.models import ChatRequest, ChatResponse, ManualCharacter
from backend.extraction import extract_novel, load_characters, load_scenes, get_graph_data
from backend.chat import chat, list_sessions, conversations

app = FastAPI(title="Novel Character Simulation")

# Serve frontend static files
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
async def index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.post("/upload")
async def upload_novel(file: UploadFile = File(...)):
    """Upload a novel text file and trigger character extraction."""
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    file_path = os.path.join(data_dir, file.filename)

    content = await file.read()
    # Try common encodings for Chinese text files
    text = None
    for encoding in ["utf-8", "gbk", "gb18030", "gb2312", "big5"]:
        try:
            text = content.decode(encoding)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    if text is None:
        text = content.decode("utf-8", errors="replace")

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(text)

    result = await extract_novel(file_path)
    return result


@app.get("/characters")
async def get_characters():
    """List all extracted characters."""
    return load_characters()


@app.get("/characters/{character_id}")
async def get_character(character_id: str):
    """Get character detail."""
    characters = load_characters()
    character = next((c for c in characters if c["id"] == character_id), None)
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    return character


@app.get("/graph")
async def get_graph():
    """Get graph data for vis.js visualization."""
    return get_graph_data()


@app.get("/scenes")
async def get_scenes():
    """List all extracted scenes."""
    return load_scenes()


@app.post("/chat", response_model=ChatResponse)
async def chat_with_character(req: ChatRequest):
    """Send a message to a character in a scene."""
    manual = req.manual_character.model_dump() if req.manual_character else None
    result = await chat(
        session_id=req.session_id,
        character_id=req.character_id,
        message=req.message,
        scene_id=req.scene_id,
        manual_character=manual,
    )
    return ChatResponse(**result)


@app.get("/sessions")
async def get_sessions():
    """List active chat sessions."""
    return list_sessions()


@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Clear a chat session."""
    if session_id in conversations:
        del conversations[session_id]
    return {"status": "ok"}
