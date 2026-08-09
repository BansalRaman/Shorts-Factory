import os
import requests
import config


def _search_pexels(keyword: str) -> str | None:
    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": config.PEXELS_API_KEY}
    params = {"query": keyword, "orientation": "portrait", "per_page": 3}
    r = requests.get(url, headers=headers, params=params, timeout=20)
    r.raise_for_status()
    videos = r.json().get("videos", [])
    for v in videos:
        for f in v.get("video_files", []):
            if f.get("width", 0) <= 1080 and f.get("link"):
                return f["link"]
    return None


def _search_pixabay(keyword: str) -> str | None:
    url = "https://pixabay.com/api/videos/"
    params = {"key": config.PIXABAY_API_KEY, "q": keyword, "orientation": "vertical", "per_page": 3}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    hits = r.json().get("hits", [])
    if hits:
        return hits[0]["videos"]["medium"]["url"]
    return None


def fetch_clip(keyword: str, out_path: str) -> bool:
    """Try Pexels then Pixabay. Returns True if a clip was downloaded to out_path."""
    for search_fn in (_search_pexels, _search_pixabay):
        try:
            link = search_fn(keyword)
        except Exception as e:
            print(f"[warn] search failed for '{keyword}': {e}")
            continue
        if link:
            try:
                resp = requests.get(link, timeout=60)
                resp.raise_for_status()
                with open(out_path, "wb") as f:
                    f.write(resp.content)
                return True
            except Exception as e:
                print(f"[warn] download failed for '{keyword}': {e}")
    return False


def fetch_all(keywords: list[str], work_dir: str) -> list[str]:
    os.makedirs(work_dir, exist_ok=True)
    paths = []
    for i, kw in enumerate(keywords):
        out_path = os.path.join(work_dir, f"clip_{i}.mp4")
        if fetch_clip(kw, out_path):
            paths.append(out_path)
        else:
            print(f"[warn] no footage found for '{kw}', skipping")
    return paths
