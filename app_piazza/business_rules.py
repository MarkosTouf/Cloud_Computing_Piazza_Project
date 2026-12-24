from datetime import datetime, timezone

def get_current_time():
    current_time = datetime.now(timezone.utc)
    return current_time

def post_is_expired(current_time: datetime, post_request_expiry_time:datetime) -> bool:
    return current_time >= post_request_expiry_time

def status_at(current_time:datetime, post_expiry_time:datetime) -> str:
    status = "Live" if current_time < post_expiry_time else "Expired"
    return status

def self_reaction(user_id, author_id) -> bool:
    return user_id == author_id

def get_activity_score(reaction_counts):
    score = reaction_counts.get("like_count") + reaction_counts.get("dislike_count")
    return score

def get_most_active_post(topic_post_list):

    most_active_post = []
    overall_score_most_active_post = ()

    for topic_post in topic_post_list: # loop comparing each topic_post to existing most active post

        # this post of new iteration to compare with pre existing most active:
        # This post:
        activity_score = topic_post.get("activity_score")
        creation_timestamp = topic_post.get("creation_timestamp")
        this_post_id = topic_post.get("post_id")
        this_post = topic_post.get("post")

        overall_score_this_post = (activity_score, creation_timestamp, -this_post_id)  

        # New comparison:
        # comparison of this post to existing most_active_post to define new most_active_post for this iteration

        if overall_score_this_post > overall_score_most_active_post:
            # less_active_post = most_active_post
            most_active_post = [this_post]
            overall_score_most_active_post = overall_score_this_post 

    return most_active_post



