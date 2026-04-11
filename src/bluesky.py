#Takes the hashtags and keywords JSON from expander.py and queries bluesky's api for them
#Input: expander JSON
#Output: BlueSky relevant data in JSON format

from dotenv import load_dotenv
import os
import atproto
import json

from expander import expand_category

load_dotenv()

bluesky_handle = os.getenv("BLUESKY_HANDLE")
bluesky_password = os.getenv("BLUESKY_APP_PASSWORD")

client = atproto.Client()

client.login(bluesky_handle, bluesky_password)

def bluesky_search(expander_results):
    hashtags= expander_results["hashtags"]
    keywords= expander_results["keywords"]
    results = []
    for hashtag in hashtags:
        response = client.app.bsky.feed.search_posts(params={"q": hashtag, "limit": 20})
        results.extend(response.posts)

    for keyword in keywords:
        response = client.app.bsky.feed.search_posts(params={"q": keyword, "limit": 20})
        results.extend(response.posts)
    normalised = []
    for post in results:
        normalised.append({
            "id": post.cid,
            "text": post.record.text,
            "likes": post.like_count,
            "reposts": post.repost_count,
            "replies": post.reply_count,
            "created_at": post.record.created_at
        })
    return normalised

if __name__ == "__main__":
    result = expand_category("Pet Supplies")
    print("Result:", result)
    expander_data = json.loads(result)
    posts = bluesky_search(expander_data)
    print(posts)