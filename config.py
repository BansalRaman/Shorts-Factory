import os

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY")
PIXABAY_API_KEY = os.environ.get("PIXABAY_API_KEY")

VIDEOS_PER_DAY = int(os.environ.get("VIDEOS_PER_DAY", "5"))
NUM_AGENTS = int(os.environ.get("NUM_AGENTS", "3"))  # competing candidates before judging

VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
TARGET_SECONDS = 30  # short-form sweet spot

# Pipe-separated list of sub-niches this channel rotates through, e.g.
# "weird gaming facts|funny gaming fails|obscure game history"
_niche_pool_raw = os.environ.get(
    "NICHE_POOL",
    os.environ.get("NICHE", "bite-sized surprising facts and 'did you know' style content, broad general audience"),
)
NICHE_POOL = [n.strip() for n in _niche_pool_raw.split("|") if n.strip()]

# Chance (0-1) that a given video is seeded with a real trending topic instead
# of a plain niche pick. Falls back to niche-only if trending fetch fails.
TRENDING_MIX_RATIO = float(os.environ.get("TRENDING_MIX_RATIO", "0.4"))
TRENDING_REGION = os.environ.get("TRENDING_REGION", "united_states")

WORK_DIR = os.environ.get("WORK_DIR", "./work")
MUSIC_DIR = "./assets/music"
