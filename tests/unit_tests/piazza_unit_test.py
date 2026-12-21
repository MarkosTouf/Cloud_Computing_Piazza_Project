import pytest
from datetime import datetime, timezone, timedelta
from business_rules import post_is_expired, self_reaction, status_at, get_most_active_post, get_activity_score
from security import hash_password, verify_password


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

def test_activity_score():
    reaction_counts = {"like_count": 3, "dislike_count": 2}
    expected = 5
    assert get_activity_score(reaction_counts) == expected

@pytest.mark.parametrize("score_diff, day_diff, id_diff, expected", [(500,-1,10,["other_post"]), (-500,1,-10,["this_post"]), (0,1,10,["other_post"]), (0,-1,-10,["this_post"]), (0,0,-10,["other_post"]), (0,0,+10,["this_post"])])
def test_most_active_post(score_diff,day_diff,id_diff, expected):

    topic = "topic"

    # This post:
    activity_score = 1000
    creation_timestamp = datetime(2026, 11, 1, 12, tzinfo=timezone.utc)
    post_id = 100
    post = "this_post"
    this_topic_post = {"topic_name":topic, "post_id":post_id, "activity_score":activity_score, "creation_timestamp":creation_timestamp, "post":post }

    # Other post:
    other_activity_score = activity_score + score_diff
    other_creation_timestamp = creation_timestamp + timedelta(days=day_diff, hours=0, minutes=0)
    other_post_id = post_id + id_diff
    other_post = "other_post"
    other_topic_post = {"topic_name":topic, "post_id":other_post_id, "activity_score":other_activity_score, "creation_timestamp":other_creation_timestamp, "post":other_post }

    topic_post_list = [this_topic_post, other_topic_post]

    assert get_most_active_post(topic_post_list) == expected

def test_empty_ranking_results():
    empty_topic_post_list = []
    expected = []
    assert get_most_active_post(empty_topic_post_list) == expected
 
def test_password_hash():
    password = "123456789123"
    hashed_password = hash_password(password)
    assert hashed_password != password

def test_salt_password_hash():
    password = "123456789123"
    hash_same_password_1 = hash_password(password) 
    hash_same_password_2 = hash_password(password) # hash of same password should be different due to different salt
    assert hash_same_password_1 != hash_same_password_2

def test_verify_same_password():
    password = "123456789123"
    hashed_password = hash_password(password) 
    verification = verify_password(password, hashed_password)
    assert verification is True

def test_verify_diff_password():
    password = "123456789123"
    hashed_password = hash_password(password) 
    diff_password = "123456789122" # last character changed
    verification = verify_password(diff_password, hashed_password)
    assert verification is False



