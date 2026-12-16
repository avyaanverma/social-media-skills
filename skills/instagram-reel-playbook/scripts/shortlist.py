"""Shortlist dated Reel observations offline. Handle matches still need evidence review."""
import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

IST = timezone(timedelta(hours=5, minutes=30))


def local_time(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("missing timezone")
    return stamp.astimezone(IST)


def shortcode(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in {"instagram.com", "www.instagram.com", "m.instagram.com"}:
        raise ValueError("not an Instagram URL")
    match = re.fullmatch(r"/(?:[\w.]+/)?reels?/([A-Za-z0-9_-]+)/?", parsed.path)
    if not match:
        raise ValueError("expected a Reel permalink")
    return match[1]


def summarize(rows, brands, now):
    grouped = {}
    invalid = []
    excluded = 0
    for index, row in enumerate(rows):
        try:
            code = shortcode(row["url"])
            posted = local_time(row["published_at"])
            checked = local_time(row["checked_at"])
            if not (posted.date() == now.date() and posted <= checked <= now):
                excluded += 1
                continue
            plays = row.get("plays")
            if plays is not None and (type(plays) is not int or plays < 0):
                raise ValueError("invalid plays")
            matches = []
            for comment in row.get("comments", []):
                author = comment["author"].strip().lower().lstrip("@")
                if author in brands and comment["text"].strip() and comment["evidence_url"].startswith("https://"):
                    matches.append(comment)
            grouped.setdefault(code, []).append((checked, posted, plays, matches))
        except (KeyError, AttributeError, TypeError, ValueError) as exc:
            invalid.append({"row": index, "error": str(exc)})

    results = []
    for code, history in grouped.items():
        history.sort(key=lambda item: item[0])
        checked, posted, _, _ = history[-1]
        readings = {stamp: plays for stamp, _, plays, _ in history if plays is not None}
        rate = None
        if len(readings) >= 2:
            earlier, later = list(readings)[-2:]
            change = readings[later] - readings[earlier]
            if change >= 0:
                rate = round(change * 3600 / (later - earlier).total_seconds())
        matches = {(item["author"], item["text"]): item for _, _, _, items in history for item in items}
        results.append({
            "url": f"https://www.instagram.com/reel/{code}/",
            "published_ist": posted.isoformat(), "checked_ist": checked.isoformat(),
            "plays": readings[max(readings)] if readings else None,
            "plays_checked_ist": max(readings).isoformat() if readings else None,
            "plays_per_hour": rate, "brand_evidence_to_review": list(matches.values())
        })
    results.sort(key=lambda row: (row["plays_per_hour"] or 0, row["plays"] or 0, row["published_ist"]), reverse=True)
    return results, excluded, invalid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    parser.add_argument("--brands", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--as-of", type=local_time)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("limit must be positive")
    brands = {s.strip().lower().lstrip("@") for s in args.brands.read_text().splitlines() if s.strip()}
    rows = json.loads(args.observations.read_text())
    if not isinstance(rows, list):
        parser.error("expected a JSON array")
    results, excluded, invalid = summarize(rows, brands, args.as_of or datetime.now(IST))
    print(json.dumps({
        "unique_today": len(results), "outside_time_window": excluded, "invalid": invalid,
        "review": [r for r in results if r["brand_evidence_to_review"]][:args.limit],
        "unconfirmed": [r for r in results if not r["brand_evidence_to_review"]][:args.limit]
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
