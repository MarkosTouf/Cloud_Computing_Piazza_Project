
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from datetime import datetime, timezone
from security import get_current_user
from business_rules import more_active_post

from db_queries import return_reaction_counts, db_query_topics_posts

import models
import schemas

router = APIRouter(dependencies=[Depends(get_current_user)]) # it validates for existing, invalid, expired token and authenticated user


# these endpoints will have prefix "topics":

def get_activity_score(reaction_counts):
    score = reaction_counts.get("like_count") + reaction_counts.get("dislike_count")
    return score

def get_most_active_post(topic_post_list):

    most_active_post = []
    overall_score_most_active_post = ()

    for topic_post in topic_post_list:

        activity_score = topic_post.get("activity_score")
        creation_timestamp = topic_post.get("creation_timestamp")
        this_post_id = topic_post.get("post_id")
        this_post = topic_post.get("post")

        overall_score_this_post = (activity_score, creation_timestamp, -this_post_id)  
        
        if overall_score_this_post > overall_score_most_active_post:
            # less_active_post = most_active_post
            most_active_post = [this_post]
            overall_score_most_active_post = overall_score_this_post 

    return most_active_post


@router.get("/{topic}/most-active", response_model = list[schemas.PostCreate_Response], status_code = 200) #"/topics/{topic}"
def get_topic_active_post(topic: schemas.Valid_Topics , db: Session = Depends(get_db)):

    current_time = datetime.now(timezone.utc)

    topics_posts = db_query_topics_posts(db, topic, current_time, "Live")

    topic_post_list = []

    for topic_record, post in topics_posts:

        reaction_counts = return_reaction_counts(db, topic_record.post_id)

        activity_score = get_activity_score(reaction_counts)

        criteria_item = {"topic_name":topic_record.topic_name, "post_id":topic_record.post_id, "activity_score":activity_score, "creation_timestamp":post.creation_timestamp, "post":post }

        topic_post_list.append(criteria_item)

    most_active_post = get_most_active_post(topic_post_list) # get most active post from the list of post that are live for the topic in API request.

    return(most_active_post)









    






