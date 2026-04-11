#Ties all of the files together to call at once
#Input: Categories
#Output: Top 5 products based on velocity and sentiment as they relate to the users input

import json

from expander import expand_category
from filter import filter_posts
from processor import process_posts
from qualifier import rank_products
from bluesky import bluesky_search

def run_pipeline(category):
    raw_expansion = expand_category(category)
    expansion_data = json.loads(raw_expansion)
    raw_posts = bluesky_search(expansion_data)
    raw_posts = raw_posts[:20]
    filtered_post = filter_posts(raw_posts, category)
    processed_posts = process_posts(filtered_post)
    ranked_products = rank_products(processed_posts, category)

    return ranked_products

if __name__ == "__main__":
    results = run_pipeline("pet supplies")
    print(json.dumps(results, indent=2))