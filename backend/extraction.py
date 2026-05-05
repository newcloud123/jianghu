import os
import json
import asyncio
import numpy as np
from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete_if_cache
from lightrag.utils import EmbeddingFunc

from openai import AsyncOpenAI

from backend.config import (
    LLM_API_KEY, LLM_BASE_URL, LLM_MODEL,
    EMBEDDING_API_KEY, EMBEDDING_BASE_URL, EMBEDDING_MODEL, EMBEDDING_DIM,
    RAG_WORKING_DIR, CHARACTERS_FILE, SCENES_FILE,
)

embedding_client = AsyncOpenAI(base_url=EMBEDDING_BASE_URL, api_key=EMBEDDING_API_KEY)


async def llm_model_func(prompt, system_prompt=None, history_messages=[], keyword_extraction=False, **kwargs) -> str:
    return await openai_complete_if_cache(
        LLM_MODEL,
        prompt,
        system_prompt=system_prompt,
        history_messages=history_messages,
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL,
        **kwargs,
    )


async def embedding_func(texts: list[str]) -> np.ndarray:
    response = await embedding_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts,
    )
    return np.array([item.embedding for item in response.data], dtype=np.float32)


def _get_rag():
    os.makedirs(RAG_WORKING_DIR, exist_ok=True)
    return LightRAG(
        working_dir=RAG_WORKING_DIR,
        llm_model_func=llm_model_func,
        embedding_func=EmbeddingFunc(
            embedding_dim=EMBEDDING_DIM,
            max_token_size=8192,
            func=embedding_func,
        ),
        addon_params={
            "entity_types": ["person", "organization", "location", "event"],
            "language": "Chinese",
        },
    )


async def extract_novel(file_path: str) -> dict:
    """Process a novel text file through LightRAG and extract characters/scenes."""
    rag = _get_rag()
    await rag.initialize_storages()

    with open(file_path, "r", encoding="utf-8") as f:
        novel_text = f.read()

    # Insert into LightRAG (triggers chunking, entity extraction, graph construction)
    await rag.ainsert(novel_text)

    # Query for characters
    try:
        characters_raw = await rag.aquery(
            "请列出这部小说中的所有主要人物，包括每个人物的姓名、性格特点、背景故事、以及他们经历过的重大事件。"
            "请用JSON格式输出，格式为：[{\"name\": \"姓名\", \"personality\": \"性格\", \"background\": \"背景\", \"events\": [\"事件1\", \"事件2\"]}]",
            param=QueryParam(mode="hybrid"),
        )
    except Exception as e:
        print(f"Character query failed: {e}")
        characters_raw = None

    # Query for relationships
    try:
        relationships_raw = await rag.aquery(
            "请列出这部小说中所有人物之间的关系，用JSON格式输出："
            "[{\"source\": \"人物A\", \"target\": \"人物B\", \"relation\": \"关系描述\"}]",
            param=QueryParam(mode="hybrid"),
        )
    except Exception as e:
        print(f"Relationship query failed: {e}")
        relationships_raw = None

    # Query for scenes
    try:
        scenes_raw = await rag.aquery(
            "请列出这部小说中最精彩的高燃片段/场景，包括地点、参与人物、主要事件。"
            "请用JSON格式输出：[{\"name\": \"场景名\", \"location\": \"地点\", \"participants\": [\"人物1\", \"人物2\"], \"description\": \"事件描述\", \"source_text\": \"原文片段\"}]",
            param=QueryParam(mode="hybrid"),
        )
    except Exception as e:
        print(f"Scene query failed: {e}")
        scenes_raw = None

    # Parse results
    characters = _parse_json_from_text(characters_raw, [])
    relationships = _parse_json_from_text(relationships_raw, [])
    scenes = _parse_json_from_text(scenes_raw, [])

    # Add IDs and relationships to characters
    for i, char in enumerate(characters):
        char["id"] = f"char_{i}"
        char_name = char.get("name", "")
        char["relationships"] = [
            r for r in relationships
            if r.get("source") == char_name or r.get("target") == char_name
        ]

    for i, scene in enumerate(scenes):
        scene["id"] = f"scene_{i}"

    # Save to files
    with open(CHARACTERS_FILE, "w", encoding="utf-8") as f:
        json.dump(characters, f, ensure_ascii=False, indent=2)
    with open(SCENES_FILE, "w", encoding="utf-8") as f:
        json.dump(scenes, f, ensure_ascii=False, indent=2)

    await rag.finalize_storages()

    return {
        "characters_count": len(characters),
        "scenes_count": len(scenes),
        "relationships_count": len(relationships),
    }


def _parse_json_from_text(text, default):
    """Try to extract JSON array from LLM response text."""
    import re
    if not text or not isinstance(text, str):
        return default
    # Try to find JSON array in the text
    json_match = re.search(r'\[.*\]', text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
    # Try the whole text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return default


def load_characters() -> list[dict]:
    if os.path.exists(CHARACTERS_FILE):
        with open(CHARACTERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def load_scenes() -> list[dict]:
    if os.path.exists(SCENES_FILE):
        with open(SCENES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def get_graph_data() -> dict:
    """Build graph data for vis.js visualization from characters and relationships."""
    characters = load_characters()
    nodes = []
    edges = []
    edge_set = set()

    for char in characters:
        nodes.append({
            "id": char["id"],
            "label": char["name"],
            "title": char.get("personality", ""),
        })
        for rel in char.get("relationships", []):
            source_name = rel.get("source", "")
            target_name = rel.get("target", "")
            # Find character IDs by name
            source_id = next((c["id"] for c in characters if c["name"] == source_name), None)
            target_id = next((c["id"] for c in characters if c["name"] == target_name), None)
            if source_id and target_id:
                edge_key = tuple(sorted([source_id, target_id]))
                if edge_key not in edge_set:
                    edge_set.add(edge_key)
                    edges.append({
                        "from": source_id,
                        "to": target_id,
                        "label": rel.get("relation", ""),
                    })

    return {"nodes": nodes, "edges": edges}
