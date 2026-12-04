from datetime import datetime, timezone

from processor import calculate_velocity, deduplicate_posts, process_posts

NOW = datetime(2026, 4, 10, 12, 0, tzinfo=timezone.utc)


def post(id, likes, replies, created_at):
    return {"id": id, "text": "x", "likes": likes, "reposts": 0, "replies": replies, "created_at": created_at}


def test_dedup_keeps_first():
    posts = [post("a", 1, 0, "2026-04-10T10:00:00Z"), post("a", 99, 0, "2026-04-10T10:00:00Z")]
    assert [p["likes"] for p in deduplicate_posts(posts)] == [1]


def test_velocity_is_engagement_per_hour():
    assert calculate_velocity(post("a", 8, 2, "2026-04-10T10:00:00Z"), now=NOW) == 5.0


def test_future_timestamp_does_not_go_negative():
    assert calculate_velocity(post("a", 1, 0, "2026-04-10T13:00:00Z"), now=NOW) > 0


def test_fractional_seconds_parse():
    assert calculate_velocity(post("a", 1, 0, "2026-04-10T10:00:00.123456789Z"), now=NOW) > 0


def test_sorted_by_velocity_desc():
    posts = [post("slow", 1, 0, "2026-04-09T12:00:00Z"), post("fast", 50, 10, "2026-04-10T11:00:00Z")]
    assert [p["id"] for p in process_posts(posts, now=NOW)] == ["fast", "slow"]
