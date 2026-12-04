# Deduplicates posts and scores each one by engagement velocity
# Input: list of posts
# Output: deduplicated posts sorted by velocity, highest first

from datetime import datetime, timezone

MIN_HOURS_OLD = 0.01  # floor so brand-new (or clock-skewed future) posts don't divide by zero or go negative


def deduplicate_posts(posts):
    seen_ids = set()
    deduplicated = []
    for post in posts:
        if post["id"] not in seen_ids:
            seen_ids.add(post["id"])
            deduplicated.append(post)
    return deduplicated


def parse_timestamp(value):
    value = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        # Python 3.9 can't parse some fractional-second formats; drop the fraction
        return datetime.fromisoformat(value.split(".")[0] + "+00:00")


def calculate_velocity(post, now=None):
    now = now or datetime.now(timezone.utc)
    hours_old = (now - parse_timestamp(post["created_at"])).total_seconds() / 3600
    hours_old = max(hours_old, MIN_HOURS_OLD)
    return (post["likes"] + post["replies"]) / hours_old


def process_posts(posts, now=None):
    processed = deduplicate_posts(posts)
    for post in processed:
        post["velocity"] = calculate_velocity(post, now=now)
    processed.sort(key=lambda post: post["velocity"], reverse=True)
    return processed


if __name__ == "__main__":
    from bluesky import bluesky_search
    from expander import expand_category

    print(process_posts(bluesky_search(expand_category("Pet Supplies"))))
