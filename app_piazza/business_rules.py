from datetime import datetime

def post_is_expired(current_time: datetime, post_request_expiry_time:datetime) -> bool:
    return current_time >= post_request_expiry_time

def status_at(current_time:datetime, post_expiry_time:datetime) -> str:
    status = "Live" if current_time < post_expiry_time else "Expired"
    return status

def self_reaction(user_id, author_id) -> bool:
    return user_id == author_id

def more_active_post(overall_score_this_post,overall_score_most_active_post):
    return overall_score_this_post > overall_score_most_active_post
