import config
from agents.base import generate_candidates, judge

PERSONAS = [
    "MrBeast-style hook writer: cold open with a shocking claim in the first 3 words",
    "Curious-narrator style: frames it as a mystery being unraveled",
    "Fast-cut listicle style: numbered escalating facts building to a twist ending",
    "Contrarian style: opens by debunking a common belief",
]

RUBRIC = """
Score 1-10 on each, best total wins:
- Hook: does the first line stop a scroll in under 1 second of reading?
- Retention: does it keep escalating so there's a reason to watch to the end?
- Clarity: is it easy to follow read aloud at speaking pace?
- Loop/share potential: would someone comment, share, or rewatch?
Length must fit ~30 seconds spoken (roughly 70-90 words).
"""


def write_script(topic_hint: str | None = None) -> dict:
    topic_line = f"Topic seed: {topic_hint}" if topic_hint else "Pick any strong topic yourself."
    prompt = f"""
Write a script for a YouTube Short in the niche: {config.NICHE}.
{topic_line}

Requirements:
- 70-90 words, written to be read aloud (natural spoken rhythm, short sentences).
- First line must be a scroll-stopping hook.
- End with a punchy final line (twist, payoff, or call to action), not a trail-off.
- Output ONLY the script text, no title, no labels, no stage directions.
"""
    candidates = generate_candidates(prompt, config.NUM_AGENTS, PERSONAS)
    best = judge(candidates, RUBRIC)

    return {
        "script": best,
        "candidates_considered": len(candidates),
    }
