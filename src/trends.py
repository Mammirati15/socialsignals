# Takes the keywords from expander.py and queries Google Trends for them
# Input: expander dict
# Output: list of keyword trend summaries

import time

_pytrends = None


def get_client():
    # Created on first use: TrendReq makes a network call when it is constructed
    global _pytrends
    if _pytrends is None:
        from pytrends.request import TrendReq

        _pytrends = TrendReq(hl="en-US", tz=360)
    return _pytrends


def get_trend_scores(expander_results, client=None):
    pytrends = client or get_client()
    results = []

    for keyword in expander_results["keywords"]:
        pytrends.build_payload([keyword], timeframe="today 1-m")
        data = pytrends.interest_over_time()

        if not data.empty:
            last_7 = data[keyword][-7:].mean()
            prev_7 = data[keyword][-14:-7].mean()
            results.append({
                "keyword": keyword,
                "avg_interest": round(float(data[keyword].mean()), 2),
                "trend_direction": "climbing" if last_7 > prev_7 else "flat",
            })
        time.sleep(1)  # Google Trends rate limits aggressively
    return results


if __name__ == "__main__":
    print(get_trend_scores({"hashtags": ["#PetSupplies"], "keywords": ["dog toys", "cat litter", "pet bed"]}))
