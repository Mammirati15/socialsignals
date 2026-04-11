#Expands the category or user input into relevant keywords and hashtags
#Input: String, user category
#Output: JSON of hashtags and keywords

import anthropic
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=api_key)

def expand_category(category):
    prompt = f""" 
    You are given a merchant category: {category}

    Return only JSON, no markdown, no backticks, containing the 5 most relevant hashtags in 
    #hashtag format and 10 keywords. We are searching these 
    against Bluesky to identify trending products in this 
    category. Prioritise precision over breadth — only include 
    hashtags and keywords where real buyers discuss purchasing 
    decisions.

    Return only raw JSON. No markdown, no backticks, 
    no code fences, no explanation. Just the JSON object:

    {{
        "hashtags": [],
        "keywords": []
    }}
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
    return result

if __name__ == "__main__":
    result = expand_category("pet supplies")
    print(result)