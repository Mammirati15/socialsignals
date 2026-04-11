from datetime import datetime, timezone
import json
from expander import expand_category
from bluesky import bluesky_search

def deduplicate_posts(posts):
    seen_ids = set()
    deduplicated = []
    for post in posts:
        if post["id"] not in seen_ids:
            seen_ids.add(post["id"])
            deduplicated.append(post)
    return deduplicated

def calculate_velocity(post):
    created_at = post["created_at"].replace("Z", "+00:00")
    try:
        post_time = datetime.fromisoformat(created_at)
    except ValueError:
        created_at = created_at.split(".")[0] + "+00:00"
        post_time = datetime.fromisoformat(created_at)
    now = datetime.now(timezone.utc)
    hours_old = (now - post_time).total_seconds() / 3600
    if hours_old == 0:
        hours_old = 0.01
    velocity = (post["likes"] + post["replies"]) / hours_old
    return velocity

def process_posts(posts):
    filtered_posts = deduplicate_posts(posts)
    for post in filtered_posts:
        post["velocity"] = calculate_velocity(post)
    filtered_posts.sort(key=lambda post: post["velocity"], reverse=True)
    return filtered_posts

if __name__ == "__main__":
    new_category = expand_category("Pet Supplies")
    print("Raw output:", new_category)
    expander_data = json.loads(new_category)
    search_results = bluesky_search(expander_data)
    processed_return = process_posts(search_results)
    print(processed_return)