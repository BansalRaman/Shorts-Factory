import os
import subprocess
import config


def _write_srt(script: str, duration: float, out_path: str):
    """Very simple even-split captions across the voiceover duration."""
    words = script.split()
    chunk_size = 6
    chunks = [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
    per_chunk = duration / max(len(chunks), 1)

    def fmt(t):
        h, rem = divmod(t, 3600)
        m, s = divmod(rem, 60)
        ms = (s - int(s)) * 1000
        return f"{int(h):02}:{int(m):02}:{int(s):02},{int(ms):03}"

    with open(out_path, "w") as f:
        for i, chunk in enumerate(chunks):
            start = i * per_chunk
            end = start + per_chunk
            f.write(f"{i+1}\n{fmt(start)} --> {fmt(end)}\n{chunk}\n\n")


def build_video(clip_paths: list[str], voice_path: str, music_path: str | None,
                 script: str, duration: float, out_path: str, work_dir: str) -> str:
    os.makedirs(work_dir, exist_ok=True)

    # 1. Concatenate + scale/crop clips to fill the voiceover duration
    concat_list = os.path.join(work_dir, "concat.txt")
    per_clip = duration / max(len(clip_paths), 1)
    scaled_clips = []
    for i, clip in enumerate(clip_paths):
        scaled = os.path.join(work_dir, f"scaled_{i}.mp4")
        subprocess.run([
            "ffmpeg", "-y", "-i", clip, "-t", str(per_clip),
            "-vf", f"scale={config.VIDEO_WIDTH}:{config.VIDEO_HEIGHT}:force_original_aspect_ratio=increase,"
                   f"crop={config.VIDEO_WIDTH}:{config.VIDEO_HEIGHT}",
            "-an", scaled,
        ], check=True, capture_output=True)
        scaled_clips.append(scaled)

    with open(concat_list, "w") as f:
        for c in scaled_clips:
            f.write(f"file '{os.path.abspath(c)}'\n")

    silent_concat = os.path.join(work_dir, "concat_silent.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
        "-c", "copy", silent_concat,
    ], check=True, capture_output=True)

    # 2. Captions
    srt_path = os.path.join(work_dir, "captions.srt")
    _write_srt(script, duration, srt_path)

    # 3. Mix voice + music (music ducked under voice)
    audio_mixed = os.path.join(work_dir, "audio_mixed.mp3")
    if music_path and os.path.exists(music_path):
        subprocess.run([
            "ffmpeg", "-y", "-i", voice_path, "-i", music_path,
            "-filter_complex",
            "[1:a]volume=0.15,aloop=loop=-1:size=2e9[music];"
            "[0:a][music]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "[aout]", audio_mixed,
        ], check=True, capture_output=True)
    else:
        audio_mixed = voice_path

    # 4. Burn captions + mux final audio
    subprocess.run([
        "ffmpeg", "-y", "-i", silent_concat, "-i", audio_mixed,
        "-vf", f"subtitles={srt_path}:force_style='FontName=Arial,FontSize=16,"
               f"PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=3,Alignment=2,MarginV=120'",
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-c:a", "aac",
        "-shortest", out_path,
    ], check=True, capture_output=True)

    return out_path
