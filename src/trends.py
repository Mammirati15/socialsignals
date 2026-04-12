#Takes the hashtags and keywords JSON from expander.py and queries Google Trend's api for them
#Input: expander JSON
#Output: Google Trends relevant data in JSON format

from pytrends.request import TrendReq
import json
import time

pytrends = TrendReq(hl='en-US', tz=360)

def get_trend_scores(expander_results):
    keywords_list = expander_results["keywords"]
    results = []

    for keyword in keywords_list:
        pytrends.build_payload([keyword], timeframe='today 1-m')
        data = pytrends.interest_over_time()

        if not data.empty:
            avg_interest = data[keyword].mean()
            last_7 = data[keyword][-7:].mean()
            prev_7 = data[keyword][-14:-7].mean()
            trend_direction = "climbing" if last_7 > prev_7 else "flat"
            results.append({
                "keyword": keyword,
                "avg_interest": round(avg_interest, 2),
                "trend_direction": trend_direction
            })
        time.sleep(1)
    return results

if __name__ == "__main__":
    test_data = {
        "hashtags": ["#PetSupplies"],
        "keywords": ["dog toys", "cat litter", "pet bed"]
    }
    results = get_trend_scores(test_data)
    print(results)