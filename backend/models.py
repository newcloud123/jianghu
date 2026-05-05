from pydantic import BaseModel
from typing import Optional


class ManualCharacterData(BaseModel):
    name: str
    personality: str = ""
    background: str = ""
    events: list[str] = []


class ChatRequest(BaseModel):
    session_id: str
    character_id: str
    message: str
    scene_id: Optional[str] = None
    manual_character: Optional[ManualCharacterData] = None


class ChatResponse(BaseModel):
    response: str
    character_name: str


class CharacterInfo(BaseModel):
    id: str
    name: str
    personality: str
    background: str
    events: list[str]
    relationships: list[dict]


class SceneInfo(BaseModel):
    id: str
    name: str
    location: str
    participants: list[str]
    description: str
    source_text: str


class ManualCharacter(BaseModel):
    name: str
    personality: str
    background: str
    events: list[str] = []
