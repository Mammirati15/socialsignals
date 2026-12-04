# Ties all of the steps together
# Input: category
# Output: top 5 products by velocity, sentiment and trend data for that category

import json
import logging

from bluesky import bluesky_search
from expander import expand_category
from filter import filter_posts
from processor import process_posts
from qualifier import rank_products
from trends import get_trend_scores

MAX_POSTS = 20        # caps Claude calls in the filter step (one call per post)
MAX_TREND_KEYWORDS = 5  # Google Trends rate limits hard


def run_pipeline(category):
    expansion = expand_category(category)
    raw_posts = bluesky_search(expansion)[:MAX_POSTS]
    trends = get_trend_scores({
        "hashtags": expansion["hashtags"],
        "keywords": expansion["keywords"][:MAX_TREND_KEYWORDS],
    })
    product_posts = filter_posts(raw_posts, category)
    scored_posts = process_posts(product_posts)
    return rank_products(scored_posts, trends, category)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(json.dumps(run_pipeline("pet supplies"), indent=2))
