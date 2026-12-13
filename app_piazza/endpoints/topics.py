
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db, SessionLocal, engine
from datetime import datetime, timezone

from posts import return_reaction_counts

import models

router = APIRouter()


# these endpoints will have prefix "topics":

def db_query_topics_posts(db, topic, current_time):
    topics_posts = db.query(models.Topic, models.Post).join(models.Post, models.Topic.post_id==models.Post.post_id).filter(current_time < models.Post.expiry_timestamp, models.Topic.topic_name == topic).all()
    return topics_posts

def get_activity_score(reaction_counts):
    score = reaction_counts.get("like_count") + reaction_counts.get("dislike_count")
    return score

def get_most_active_post(topic_post_list):

    most_active_post = []
    overall_score_most_active_post = ()

    for topic_post in topic_post_list:

        activity_score = topic_post.get("activity_score")
        creation_timestamp = topic_post.get("creation_timestamp")
        post_id = topic_post.get("post_id")

        overall_score_this_post = (activity_score, creation_timestamp, -post_id)

        if overall_score_this_post > overall_score_most_active_post:

            most_active_post = [topic_post.get("post")]
            overall_score_most_active_post = overall_score_this_post 

    return most_active_post


@router.get("/{topic}/most-active", status_code = 200) #"/topics/{topic}"
def get_topic_active_post(topic: str, db: Session = Depends(get_db)):

    current_time = datetime.now(timezone.utc).replace(tzinfo=None)

    topics_posts = db_query_topics_posts(db, topic, current_time)

    topic_post_list = []

    for topic_record, post in topics_posts:

        reaction_counts = return_reaction_counts(db, topic_record.post_id)

        activity_score = get_activity_score(reaction_counts)

        criteria_item = {"topic_name":topic_record.topic_name, "post_id":topic_record.post_id, "activity_score":activity_score, "creation_timestamp":post.creation_timestamp, "post":post }

        topic_post_list.append(criteria_item)

    most_active_post = get_most_active_post(topic_post_list) # get most active post from the list of post that are live for the topic in API request.

    return(most_active_post)









    






