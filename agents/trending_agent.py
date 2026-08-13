import config


def get_trending_topics(limit: int = 10) -> list[str]:
    """
    Pulls today's trending search terms via pytrends (unofficial, free, no key).
    This endpoint is occasionally flaky since it's unofficial — any failure just
    returns an empty list so the pipeline falls back to niche-only topics rather
    than crashing a whole run over a trends lookup.
    """
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl="en-US", tz=360)
        df = pytrends.trending_searches(pn=config.TRENDING_REGION)
        topics = df[0].tolist()[:limit]
        return [t for t in topics if t]
    except Exception as e:
        print(f"[warn] trending fetch failed, continuing niche-only: {e}")
        return []
