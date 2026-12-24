
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from datetime import datetime, timezone
from security import get_current_user
from business_rules import get_current_time, get_activity_score, get_most_active_post

from db_queries import return_reaction_counts, db_query_posts_with_topics

import models
import schemas

router = APIRouter(dependencies=[Depends(get_current_user)]) # it validates for existing, invalid, expired token and authenticated user

# these endpoints will have prefix "topics":

@router.get("/{topic}/most-active", response_model = list[schemas.PostCreate_Response], status_code = 200) #"/topics/{topic}"
def get_topic_active_post(topic: schemas.Valid_Topics , db: Session = Depends(get_db), current_time: datetime=Depends(get_current_time)):

    topics_posts = db_query_posts_with_topics(db, topic, current_time, "Live")

    topic_post_list = []

    for post in topics_posts:

        reaction_counts = return_reaction_counts(db, post.post_id)

        activity_score = get_activity_score(reaction_counts)

        criteria_item = {"topic_name":topic, "post_id":post.post_id, "activity_score":activity_score, "creation_timestamp":post.creation_timestamp, "post":post }

        topic_post_list.append(criteria_item)

    most_active_post = get_most_active_post(topic_post_list) # get most active post from the list of post that are live for the topic in API request.

    return(most_active_post)









    






