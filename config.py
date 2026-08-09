import os

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY")
PIXABAY_API_KEY = os.environ.get("PIXABAY_API_KEY")

VIDEOS_PER_DAY = int(os.environ.get("VIDEOS_PER_DAY", "5"))
NUM_AGENTS = int(os.environ.get("NUM_AGENTS", "3"))  # competing candidates before judging

VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
TARGET_SECONDS = 30  # short-form sweet spot

NICHE = os.environ.get(
    "NICHE",
    "bite-sized surprising facts and 'did you know' style content, broad general audience",
)

WORK_DIR = os.environ.get("WORK_DIR", "./work")
MUSIC_DIR = "./assets/music"
