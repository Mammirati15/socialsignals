#accept the posts and check if there is any product signal in the post. Compare it against the category input
#Input: Bluesky posts and Category Input
#Output: JSON with posts that contain product signal relevant to the category input

import anthropic
from dotenv import load_dotenv
import os
import json

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=api_key)

def filter_posts(posts, category):
    filtered = []
    for post in posts:
        if len(post["text"]) < 100:
            continue
        prompt = f"""
        Take the {post["text"]} from the provided JSON and check to see if there is anything
        representative of a product.  I want to know if there is a product mentioned in the post. If
        so is it relevant to the {category} that was input. If it was return that post in JSON format 
        Return only raw JSON. No markdown, no backticks, 
        no code fences, no explanation. Just the JSON object:
        {{
            "has_product": true or false,
            "product": "name of product or null",
            "product_brand": "brand name or null",
            "product_type": "type of product or null",
            "product_description": "brief description or null"
        }}
        If has_product is false, set all other fields to null.
        """

        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        result = response.content[0].text
        result = result.strip()
        result = result.removeprefix("```json").removeprefix("```")
        result = result.removesuffix("```")
        result = result.strip()

        try:
            product_data = json.loads(result)
        except json.JSONDecodeError:
            continue

        if product_data["has_product"] == True:
            filtered.append({**post, **product_data})

    return filtered


if __name__ == "__main__":
    test_posts = [
        {"id": "1", "text": "Just bought the Thundershirt for my anxious dog and it works amazing!", "likes": 47, "reposts": 2, "replies": 8, "created_at": "2026-04-10T12:00:00Z", "velocity": 23.4},
        {"id": "2", "text": "😂😂😂😂😂", "likes": 100, "reposts": 50, "replies": 20, "created_at": "2026-04-10T12:00:00Z", "velocity": 85.2},
        {"id": "3", "text": "Politicians are ruining everything I hate this timeline", "likes": 30, "reposts": 5, "replies": 10, "created_at": "2026-04-10T12:00:00Z", "velocity": 15.1}
    ]
    results = filter_posts(test_posts, "pet supplies")
    print(results)