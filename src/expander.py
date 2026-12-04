# Expands the category or user input into relevant keywords and hashtags
# Input: String, user category
# Output: dict of hashtags and keywords

from llm import LLMError, call_tool

SCHEMA = {
    "type": "object",
    "properties": {
        "hashtags": {
            "type": "array",
            "items": {"type": "string"},
            "maxItems": 5,
            "description": "Hashtags in #hashtag format",
        },
        "keywords": {"type": "array", "items": {"type": "string"}, "maxItems": 10},
    },
    "required": ["hashtags", "keywords"],
}


def expand_category(category, client=None):
    prompt = f"""
    You are given a merchant category: {category}

    Give the 5 most relevant hashtags and 10 keywords. We are searching these
    against Bluesky to identify trending products in this category. Prioritise
    precision over breadth: only include hashtags and keywords where real buyers
    discuss purchasing decisions.
    """
    result = call_tool(
        prompt,
        tool_name="record_search_terms",
        description="Record the hashtags and keywords to search Bluesky with.",
        schema=SCHEMA,
        client=client,
    )
    if not result.get("hashtags") and not result.get("keywords"):
        raise LLMError(f"expand_category: no hashtags or keywords returned for '{category}'")
    return result


if __name__ == "__main__":
    print(expand_category("pet supplies"))
