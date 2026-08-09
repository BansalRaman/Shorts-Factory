from groq import Groq 
import config

_client = Groq(api_key=config.GROQ_API_KEY)
_MODEL_NAME = "llama-3.3-70b-versatile"
def call_llm(prompt: str, temperature: float = 0.9) -> str: 
    response = _client.chat.completions.create( model=_MODEL_NAME, messages=[{"role": "user", "content": prompt}], temperature=min(max(temperature, 0.0), 2.0), ) 
    return response.choices[0].message.content.strip() 


def generate_candidates(prompt_template: str, n: int, personas: list[str]) -> list[str]:
    """
    Fire n parallel-ish candidate generations with different personas/temperatures
    so they don't converge on the same output. Returns whatever succeeds
    (a failed candidate just means fewer options for the judge, not a crash).
    """
    candidates = []
    for i in range(n):
        persona = personas[i % len(personas)]
        temp = 0.6 + (i * 0.25)  # spread temperatures across candidates
        full_prompt = f"{prompt_template}\n\nWriting persona for this draft: {persona}"
        try:
            candidates.append(call_llm(full_prompt, temperature=min(temp, 1.3)))
        except Exception as e:
            print(f"[warn] candidate {i} failed: {e}")
    return candidates


def judge(candidates: list[str], rubric: str) -> str:
    """Ask the LLM to pick the single best candidate against a rubric. Falls back to first."""
    if not candidates:
        raise RuntimeError("No candidates to judge")
    if len(candidates) == 1:
        return candidates[0]

    numbered = "\n\n".join(f"CANDIDATE {i+1}:\n{c}" for i, c in enumerate(candidates))
    prompt = (
        f"You are a strict judge for short-form video content. Rubric:\n{rubric}\n\n"
        f"{numbered}\n\n"
        "Reply with ONLY the number of the single best candidate, nothing else."
    )
    try:
        result = call_llm(prompt, temperature=0.0)
        idx = int("".join(ch for ch in result if ch.isdigit())) - 1
        if 0 <= idx < len(candidates):
            return candidates[idx]
    except Exception as e:
        print(f"[warn] judge failed, defaulting to candidate 1: {e}")
    return candidates[0]
