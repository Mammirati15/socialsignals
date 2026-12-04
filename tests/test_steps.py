import pytest

from conftest import FakeClaude, tool_reply
from expander import expand_category
from filter import filter_posts
from llm import LLMError
from qualifier import rank_products

LONG = "I finally tried the Thundershirt on my anxious rescue dog during fireworks and it honestly calmed him down within minutes."


def test_expander_returns_dict():
    fake = FakeClaude(tool_reply("record_search_terms", {"hashtags": ["#dogs"], "keywords": ["dog toys"]}))
    assert expand_category("pets", client=fake)["keywords"] == ["dog toys"]


def test_expander_raises_on_empty():
    fake = FakeClaude(tool_reply("record_search_terms", {"hashtags": [], "keywords": []}))
    with pytest.raises(LLMError):
        expand_category("pets", client=fake)


def test_filter_skips_short_posts_and_keeps_products():
    posts = [{"id": "1", "text": "short"}, {"id": "2", "text": LONG}]
    fake = FakeClaude(tool_reply("record_product_signal", {
        "has_product": True, "product": "Thundershirt", "product_brand": "Thundershirt",
        "product_type": "anxiety vest", "product_description": "calming vest",
    }))
    out = filter_posts(posts, "pets", client=fake)
    assert len(fake.requests) == 1
    assert out[0]["id"] == "2" and out[0]["product"] == "Thundershirt"


def test_filter_raises_when_every_call_fails():
    fake = FakeClaude(LLMError("boom"), LLMError("boom"))
    with pytest.raises(LLMError, match="all 2"):
        filter_posts([{"id": "1", "text": LONG}, {"id": "2", "text": LONG}], "pets", client=fake)


def test_filter_tolerates_partial_failure():
    ok = tool_reply("record_product_signal", {
        "has_product": False, "product": None, "product_brand": None,
        "product_type": None, "product_description": None,
    })
    fake = FakeClaude(LLMError("boom"), ok)
    assert filter_posts([{"id": "1", "text": LONG}, {"id": "2", "text": LONG}], "pets", client=fake) == []


def test_rank_with_no_posts_skips_claude():
    fake = FakeClaude()
    assert rank_products([], [], "pets", client=fake) == {"recommendations": []}
    assert fake.requests == []


def test_rank_returns_structured_recommendations():
    rec = {"rank": 1, "product": "Thundershirt", "product_type": "vest",
           "product_description": "calming", "tier": "run it now", "reason": "climbing"}
    fake = FakeClaude(tool_reply("record_recommendations", {"recommendations": [rec]}))
    posts = [{"product": "Thundershirt", "product_type": "vest", "product_description": "calming", "velocity": 3.0}]
    assert rank_products(posts, [], "pets", client=fake)["recommendations"][0]["tier"] == "run it now"
