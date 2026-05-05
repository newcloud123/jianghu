from openai import AsyncOpenAI
from backend.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
from backend.extraction import load_characters, load_scenes

client = AsyncOpenAI(base_url=LLM_BASE_URL, api_key=LLM_API_KEY)

# In-memory conversation store: session_id -> list of {role, content}
conversations: dict[str, list[dict]] = {}


def build_character_prompt(character: dict, scene: dict | None = None) -> str:
    """Build system prompt from character data and optional scene context."""
    parts = [
        f"你现在要扮演小说中的角色：{character['name']}。",
        f"\n## 你的性格：\n{character.get('personality', '未知')}",
        f"\n## 你的背景：\n{character.get('background', '未知')}",
    ]

    events = character.get("events", [])
    if events:
        parts.append("\n## 你经历过的事件：")
        for event in events:
            parts.append(f"- {event}")

    relationships = character.get("relationships", [])
    if relationships:
        parts.append("\n## 你的人际关系：")
        for rel in relationships:
            other = rel.get("target") if rel.get("source") == character["name"] else rel.get("source", "")
            parts.append(f"- 与{other}：{rel.get('relation', '')}")

    if scene:
        parts.append(f"\n## 当前场景：\n{scene.get('description', '')}")
        parts.append(f"地点：{scene.get('location', '未知')}")
        participants = scene.get("participants", [])
        if participants:
            parts.append(f"在场人物：{'、'.join(participants)}")

    parts.append(
        "\n## 角色扮演要求：\n"
        "- 始终保持角色身份，用角色的口吻和风格说话\n"
        "- 回答要符合角色的性格和经历\n"
        "- 不要脱离角色，不要提到你是AI\n"
        "- 如果被问到角色不知道的事情，用角色的方式回避或推测"
    )

    return "\n".join(parts)


async def chat(session_id: str, character_id: str, message: str, scene_id: str | None = None, manual_character: dict | None = None) -> dict:
    """Send a message to a character and get a response."""
    characters = load_characters()
    character = next((c for c in characters if c["id"] == character_id), None)
    if not character:
        if manual_character:
            character = {
                "id": character_id,
                "name": manual_character.get("name", character_id),
                "personality": manual_character.get("personality", ""),
                "background": manual_character.get("background", ""),
                "events": manual_character.get("events", []),
                "relationships": [],
            }
        else:
            character = {"id": character_id, "name": character_id, "personality": "", "background": "", "events": [], "relationships": []}

    scene = None
    if scene_id:
        scenes = load_scenes()
        scene = next((s for s in scenes if s["id"] == scene_id), None)

    system_prompt = build_character_prompt(character, scene)

    # Get or create conversation history
    if session_id not in conversations:
        conversations[session_id] = []

    history = conversations[session_id]

    # Build messages
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})

    # Trim history to keep context manageable
    if len(messages) > 21:  # system + 20 turns
        messages = [messages[0]] + messages[-20:]

    response = await client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages,
    )

    assistant_msg = response.choices[0].message.content

    # Update history
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": assistant_msg})

    return {
        "response": assistant_msg,
        "character_name": character["name"],
    }


def list_sessions() -> list[dict]:
    """List all active chat sessions."""
    return [
        {"session_id": sid, "turns": len(msgs) // 2}
        for sid, msgs in conversations.items()
    ]
