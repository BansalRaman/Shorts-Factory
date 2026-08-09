import config
from agents.base import generate_candidates, judge

PERSONAS = [
    "Curiosity-gap style title: implies you must watch to find out",
    "Bold-claim style title: states something surprising directly",
    "Question style title: asks something the viewer wants answered",
]

RUBRIC = """
Score 1-10:
- Click appeal without being clickbait-misleading vs the actual script content
- Under 60 characters, no ALL CAPS spam, one emoji max
- Includes #Shorts naturally
Output format EXACTLY:
TITLE: <title>
DESCRIPTION: <one or two sentence description with 3-5 relevant hashtags>
"""


def generate_metadata(script: str) -> dict:
    prompt = f"""
Script: \"\"\"{script}\"\"\"

Write a YouTube Shorts title and description for this. Output format EXACTLY:
TITLE: <title>
DESCRIPTION: <description with hashtags>
"""
    candidates = generate_candidates(prompt, config.NUM_AGENTS, PERSONAS)
    best = judge(candidates, RUBRIC)

    title, description = "New Short #Shorts", ""
    for line in best.splitlines():
        if line.upper().startswith("TITLE:"):
            title = line.split(":", 1)[1].strip()
        elif line.upper().startswith("DESCRIPTION:"):
            description = line.split(":", 1)[1].strip()

    tags = [w.strip("#") for w in description.split() if w.startswith("#")]
    return {"title": title, "description": description, "tags": tags or ["shorts"]}
