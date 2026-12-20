import pytest
from datetime import datetime, timezone, timedelta
from business_rules import post_is_expired, self_reaction, status_at

# assert get_activity_score({"like_count": 3, "dislike_count": 2}) == 5

@pytest.mark.parametrize("seconds, expected",[(1,True),(0,True),(-1,False)])
def test_post_expiry_at_boundary(seconds, expected):
    post_expiry_time = datetime(2026, 11, 1, 12, tzinfo=timezone.utc)
    current_time = post_expiry_time + timedelta(seconds=seconds)
    assert post_is_expired(current_time, post_expiry_time) is expected

@pytest.mark.parametrize("seconds, expected",[(1,"Expired"),(0,"Expired"),(-1,"Live")])
def test_status_at_expiry_boundary(seconds, expected):
    post_expiry_time = datetime(2026, 11, 1, 12, tzinfo=timezone.utc)
    current_time = post_expiry_time + timedelta(seconds=seconds)
    assert status_at(current_time, post_expiry_time) == expected

@pytest.mark.parametrize("reactor_id, author_id,expected",[(1,2,False),(4,4,True), (10,5,False)])
def test_self_reaction(reactor_id, author_id, expected):
    assert self_reaction(reactor_id, author_id) is expected

