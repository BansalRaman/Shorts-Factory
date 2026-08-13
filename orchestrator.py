import argparse
import os
import random
import shutil
import time

import config
from agents.script_agent import write_script
from agents.visual_agent import pick_visual_keywords
from agents.footage_fetcher import fetch_all
from agents.voice_agent import generate_voiceover
from agents.music_agent import pick_music
from agents.metadata_agent import generate_metadata
from agents.trending_agent import get_trending_topics
from video_builder import build_video
from youtube_uploader import upload_video


def run_one(index: int, do_upload: bool, trending_pool: list[str]) -> bool:
    run_dir = os.path.join(config.WORK_DIR, f"video_{index}_{int(time.time())}")
    os.makedirs(run_dir, exist_ok=True)

    niche = random.choice(config.NICHE_POOL)
    use_trending = trending_pool and random.random() < config.TRENDING_MIX_RATIO
    trending_topic = random.choice(trending_pool) if use_trending else None

    print(f"\n=== Video {index} === (niche: {niche}"
          f"{', trending: ' + trending_topic if trending_topic else ''})")
    try:
        print("[1/6] Writing script (competing agents + judge)...")
        script_result = write_script(niche, trending_topic)
        script = script_result["script"]
        print(f"  -> {script[:80]}...")

        print("[2/6] Picking visual keywords (competing agents + judge)...")
        keywords = pick_visual_keywords(script)["keywords"]
        print(f"  -> {keywords}")

        print("[3/6] Fetching stock footage...")
        clips = fetch_all(keywords, os.path.join(run_dir, "clips"))
        if not clips:
            print("  -> no footage found, aborting this video")
            return False

        print("[4/6] Generating voiceover (candidate voices, best fit picked)...")
        voice_result = generate_voiceover(script, os.path.join(run_dir, "voice"))
        print(f"  -> voice={voice_result['voice']} duration={voice_result['duration']:.1f}s")

        print("[5/6] Picking background music...")
        music_path = pick_music(script)

        print("[6/6] Assembling final video...")
        out_path = os.path.join(run_dir, "final.mp4")
        build_video(
            clip_paths=clips,
            voice_path=voice_result["path"],
            music_path=music_path,
            script=script,
            duration=voice_result["duration"],
            out_path=out_path,
            work_dir=os.path.join(run_dir, "build"),
        )

        metadata = generate_metadata(script)
        print(f"  -> title: {metadata['title']}")

        if do_upload:
            upload_video(out_path, metadata["title"], metadata["description"], metadata["tags"])
        else:
            final_out = f"./output_{index}.mp4"
            shutil.copy(out_path, final_out)
            print(f"  -> saved locally to {final_out} (upload skipped)")

        return True

    except Exception as e:
        print(f"[error] video {index} failed: {e}")
        return False
    finally:
        # keep disk usage sane on repeated runs
        shutil.rmtree(run_dir, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=config.VIDEOS_PER_DAY)
    parser.add_argument("--no-upload", action="store_true")
    args = parser.parse_args()

    os.makedirs(config.WORK_DIR, exist_ok=True)

    print("Fetching today's trending topics...")
    trending_pool = get_trending_topics()
    print(f"  -> {len(trending_pool)} trending topics available"
          f"{' (fetch failed or empty, running niche-only)' if not trending_pool else ''}")

    succeeded = 0
    for i in range(args.count):
        if run_one(i, do_upload=not args.no_upload, trending_pool=trending_pool):
            succeeded += 1

    print(f"\nDone. {succeeded}/{args.count} videos completed.")


if __name__ == "__main__":
    main()
