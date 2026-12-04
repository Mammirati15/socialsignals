# Accept the posts and check if there is any product signal in the post. Compare it against the category input
# Input: Bluesky posts and Category Input
# Output: list of posts that contain product signal relevant to the category input

import logging

import anthropic

from llm import LLMError, call_tool

logger = logging.getLogger(__name__)

MIN_POST_LENGTH = 100

SCHEMA = {
    "type": "object",
    "properties": {
        "has_product": {"type": "boolean"},
        "product": {"type": ["string", "null"]},
        "product_brand": {"type": ["string", "null"]},
        "product_type": {"type": ["string", "null"]},
        "product_description": {"type": ["string", "null"], "description": "Brief description"},
    },
    "required": ["has_product", "product", "product_brand", "product_type", "product_description"],
}


def filter_posts(posts, category, client=None):
    filtered = []
    attempted = 0
    failures = 0

    for post in posts:
        if len(post["text"]) < MIN_POST_LENGTH:
            continue
        attempted += 1

        prompt = f"""
        Here is a social media post:
        <post>{post["text"]}</post>

        Is a specific named product or brand mentioned, and is it relevant to the
        category "{category}"? Only set has_product to true if you can identify a
        specific named product or brand that a merchant could actually search for
        and stock. Generic product categories like "cat litter" or "dog food" should
        be has_product false. If has_product is false, set all other fields to null.
        """
        try:
            product_data = call_tool(
                prompt,
                tool_name="record_product_signal",
                description="Record whether the post mentions a specific, relevant product.",
                schema=SCHEMA,
                client=client,
            )
        except (LLMError, anthropic.APIError) as e:
            failures += 1
            logger.warning("filter_posts: skipping post %s: %s", post.get("id"), e)
            continue

        if product_data.get("has_product") is True:
            filtered.append({**post, **product_data})

    if attempted and failures == attempted:
        raise LLMError(f"filter_posts: all {attempted} classification calls failed")
    if failures:
        logger.warning("filter_posts: %d of %d posts failed classification", failures, attempted)

    return filtered


if __name__ == "__main__":
    test_posts = [
        {"id": "1", "text": "Just bought the Thundershirt for my anxious dog and it works amazing! Honestly the best thing we have tried after months of nothing working.", "likes": 47, "reposts": 2, "replies": 8, "created_at": "2026-04-10T12:00:00Z"},
        {"id": "2", "text": "😂😂😂😂😂", "likes": 100, "reposts": 50, "replies": 20, "created_at": "2026-04-10T12:00:00Z"},
    ]
    print(filter_posts(test_posts, "pet supplies"))
