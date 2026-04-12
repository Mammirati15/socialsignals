#Qualify's the extracted products into best options based on the category input
#Input: Category and posts with product signals returned from BlueSky
#Output: Top 5 best ranked products based on input category

import anthropic
from dotenv import load_dotenv
import os
import json

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=api_key)

def rank_products(posts,trend_data, category):

    simplified = [
        {
            "product": post["product"],
            "product_type": post["product_type"],
            "product_description": post["product_description"],
            "velocity": post["velocity"]
        }
        for post in posts
    ]

    prompt = f""" 
                Here are the posts: {json.dumps(simplified)}.  
                We want to take these posts and rank the ones with the most velocity, best sentiment, and most relevance for the {category} that was input.  
                The goal is to provide the user that input the {category} with the best product to potentially sell.  That's why sentiment and velocity(how its trending and how popular it is) 
                is important.  Rank these products from best (1) to last. Return only the top 5. Also provide tier labels for the top 5, there are 3 possible tiers  the best being 'run it now', 
                next best 'great', finally 'good'.

                Here is the Google Trends data for related keywords: {json.dumps(trend_data)}
                Use this to inform your ranking — prefer products whose related keywords 
                are climbing over flat ones.

                Return only raw JSON. No markdown, no backticks, no explanation.

                {{
                    "recommendations": [
                        {{
                            "rank": 1,
                            "product": "",
                            "product_type": "",
                            "product_description": "",
                            "tier": "run it now / great / good",
                            "reason": ""
                        }}
                    ]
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
    try:
        recommendations = json.loads(result)
        return recommendations
    except json.JSONDecodeError:
        return {"recommendations": []}

if __name__ == "__main__":
    test_posts = [
        {"product": "Thundershirt", "product_type": "anxiety relief clothing", "product_description": "A shirt designed to calm anxious dogs", "velocity": 23.4},
        {"product": "Tofu Cat Litter", "product_type": "cat litter", "product_description": "Natural tofu based cat litter", "velocity": 12.1},
        {"product": "Pet Hair Removal Glove", "product_type": "grooming tool", "product_description": "Glove for removing pet hair", "velocity": 8.3}
    ]
    test_trends = [
        {"keyword": "dog anxiety", "avg_interest": 45.2, "trend_direction": "climbing"},
        {"keyword": "cat litter", "avg_interest": 72.3, "trend_direction": "climbing"},
        {"keyword": "pet grooming", "avg_interest": 31.1, "trend_direction": "flat"}
    ]
    results = rank_products(test_posts, test_trends, "pet supplies")
    print(json.dumps(results, indent=2))