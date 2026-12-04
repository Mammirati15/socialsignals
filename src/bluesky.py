# Takes the hashtags and keywords from expander.py and queries Bluesky's API for them
# Input: expander dict
# Output: list of normalised Bluesky posts

import os

import atproto
from dotenv import load_dotenv

load_dotenv()

POSTS_PER_QUERY = 5

_client = None


def get_client():
    # Log in on first use, not at import, so importing this module never hits the network
    global _client
    if _client is None:
        _client = atproto.Client()
        _client.login(os.getenv("BLUESKY_HANDLE"), os.getenv("BLUESKY_APP_PASSWORD"))
    return _client


def bluesky_search(expander_results, client=None):
    client = client or get_client()
    queries = list(expander_results.get("hashtags", [])) + list(expander_results.get("keywords", []))

    results = []
    for q in queries:
        response = client.app.bsky.feed.search_posts(params={"q": q, "limit": POSTS_PER_QUERY})
        results.extend(response.posts)

    return [
        {
            "id": post.cid,
            "text": post.record.text,
            "likes": post.like_count or 0,
            "reposts": post.repost_count or 0,
            "replies": post.reply_count or 0,
            "created_at": post.record.created_at,
        }
        for post in results
    ]


if __name__ == "__main__":
    from expander import expand_category

    print(bluesky_search(expand_category("Pet Supplies")))
