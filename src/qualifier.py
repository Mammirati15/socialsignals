# Qualifies the extracted products into best options based on the category input
# Input: Category, posts with product signals from Bluesky, Google Trends data
# Output: Top 5 ranked products for the input category

import json

from llm import LLMError, call_tool

TIERS = ["run it now", "great", "good"]

SCHEMA = {
    "type": "object",
    "properties": {
        "recommendations": {
            "type": "array",
            "maxItems": 5,
            "items": {
                "type": "object",
                "properties": {
                    "rank": {"type": "integer"},
                    "product": {"type": "string"},
                    "product_type": {"type": "string"},
                    "product_description": {"type": "string"},
                    "tier": {"type": "string", "enum": TIERS},
                    "reason": {"type": "string"},
                },
                "required": ["rank", "product", "product_type", "product_description", "tier", "reason"],
            },
        }
    },
    "required": ["recommendations"],
}


def rank_products(posts, trend_data, category, client=None):
    if not posts:
        # Nothing passed the filter. That is a real result, not an error.
        return {"recommendations": []}

    simplified = [
        {
            "product": post["product"],
            "product_type": post["product_type"],
            "product_description": post["product_description"],
            "velocity": post["velocity"],
        }
        for post in posts
    ]

    prompt = f"""
    Here are products mentioned in recent social posts: {json.dumps(simplified)}

    Rank them by velocity, sentiment, and relevance to the category "{category}".
    The goal is to give a merchant in that category the best products to potentially
    sell, so sentiment and velocity (how fast it is trending and how popular it is)
    matter. Return only the top 5, ranked best (1) to last.

    Tier each one: "run it now" is the best, then "great", then "good".

    Here is the Google Trends data for related keywords: {json.dumps(trend_data)}
    Use this to inform your ranking: prefer products whose related keywords are
    climbing over flat ones.
    """
    result = call_tool(
        prompt,
        tool_name="record_recommendations",
        description="Record the ranked product recommendations.",
        schema=SCHEMA,
        client=client,
    )
    if "recommendations" not in result:
        raise LLMError("rank_products: response missing 'recommendations'")
    return result


if __name__ == "__main__":
    test_posts = [
        {"product": "Thundershirt", "product_type": "anxiety relief clothing", "product_description": "A shirt designed to calm anxious dogs", "velocity": 23.4},
        {"product": "Tofu Cat Litter", "product_type": "cat litter", "product_description": "Natural tofu based cat litter", "velocity": 12.1},
        {"product": "Pet Hair Removal Glove", "product_type": "grooming tool", "product_description": "Glove for removing pet hair", "velocity": 8.3},
    ]
    test_trends = [
        {"keyword": "dog anxiety", "avg_interest": 45.2, "trend_direction": "climbing"},
        {"keyword": "cat litter", "avg_interest": 72.3, "trend_direction": "climbing"},
        {"keyword": "pet grooming", "avg_interest": 31.1, "trend_direction": "flat"},
    ]
    print(json.dumps(rank_products(test_posts, test_trends, "pet supplies"), indent=2))
