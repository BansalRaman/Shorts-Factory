import os
import random
import config
from agents.base import call_llm


def pick_music(script: str) -> str | None:
    """
    Picks a track from assets/music/ whose filename best matches the script's mood.
    Expects filenames like 'upbeat_energetic.mp3', 'mysterious_calm.mp3' etc so the
    LLM has something to match against. Falls back to random if matching fails.
    """
    if not os.path.isdir(config.MUSIC_DIR):
        return None
    tracks = [f for f in os.listdir(config.MUSIC_DIR) if f.lower().endswith((".mp3", ".wav", ".m4a"))]
    if not tracks:
        return None

    prompt = f"""
Script: \"\"\"{script}\"\"\"

Available background tracks (filenames hint at mood): {tracks}

Reply with ONLY the exact filename of the track whose mood best fits this script.
"""
    try:
        choice = call_llm(prompt, temperature=0.2).strip()
        if choice in tracks:
            return os.path.join(config.MUSIC_DIR, choice)
    except Exception as e:
        print(f"[warn] music matching failed: {e}")

    return os.path.join(config.MUSIC_DIR, random.choice(tracks))
