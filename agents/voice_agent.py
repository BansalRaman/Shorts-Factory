import asyncio
import os
import edge_tts

# Free, no API key. A handful of natural-sounding voices to rotate as "candidates".
VOICE_CANDIDATES = [
    "en-US-GuyNeural",
    "en-US-JennyNeural",
    "en-US-AriaNeural",
]


async def _synthesize(text: str, voice: str, out_path: str, rate: str = "+8%"):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(out_path)


def _duration_seconds(path: str) -> float:
    import subprocess
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrapper=1:nokey=1", path],
        capture_output=True, text=True,
    )
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 999.0


def generate_voiceover(script: str, work_dir: str, target_seconds: int = 30) -> dict:
    """
    Synthesizes the script with a few different voices (the 'candidates'),
    then picks whichever comes closest to the target duration for good pacing
    against a 30s short. No LLM judge needed here since this is measurable.
    """
    os.makedirs(work_dir, exist_ok=True)
    results = []
    for i, voice in enumerate(VOICE_CANDIDATES):
        out_path = os.path.join(work_dir, f"voice_{i}.mp3")
        try:
            asyncio.run(_synthesize(script, voice, out_path))
            dur = _duration_seconds(out_path)
            results.append((out_path, voice, dur))
        except Exception as e:
            print(f"[warn] voice '{voice}' failed: {e}")

    if not results:
        raise RuntimeError("All voice candidates failed")

    best = min(results, key=lambda r: abs(r[2] - target_seconds))
    return {"path": best[0], "voice": best[1], "duration": best[2]}
