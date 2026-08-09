import config
from agents.base import generate_candidates, judge

PERSONAS = [
    "Literal: match footage directly to what's being said",
    "Metaphorical: match footage to the emotional feeling of each line",
    "High-energy: favor fast motion, close-ups, dynamic footage over calm shots",
]

RUBRIC = """
Score 1-10:
- Relevance: does each keyword clearly map to a moment in the script?
- Visual variety: do the keywords avoid repeating the same shot type?
- Stock-footage feasibility: are these things that actually exist as free stock clips
  (avoid overly specific/unusual requests that won't return results)?
Output must be a comma-separated list of 4-6 short search terms, nothing else.
"""


def pick_visual_keywords(script: str) -> dict:
    prompt = f"""
Here is a Shorts script:
\"\"\"{script}\"\"\"

Break it into 4-6 short stock-footage search terms (2-3 words each) that would
visually match the script beat by beat, in order. Output ONLY a comma-separated
list, no numbering, no explanation.
"""
    candidates = generate_candidates(prompt, config.NUM_AGENTS, PERSONAS)
    best = judge(candidates, RUBRIC)
    keywords = [k.strip() for k in best.split(",") if k.strip()]
    return {"keywords": keywords}
