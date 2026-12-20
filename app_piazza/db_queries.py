# Some functions which use database models and are used by multiple files

from sqlalchemy.orm import Session
from sqlalchemy import true, select
from datetime import datetime, timezone
from fastapi import HTTPException
from business_rules import status_at
import models


def return_reaction_counts(db, post_id):
    like_count = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.value == "like").count()
    dislike_count = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.value == "dislike").count()

    reaction_counts = {"like_count": like_count , "dislike_count": dislike_count }

    return(reaction_counts)

def db_query_post(db, post_id, current_time):
    post = db.query(models.Post).filter(models.Post.post_id == post_id).first() # brings the post with the post_id.
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found.")
    post_expiry_time = post.expiry_timestamp.replace(tzinfo=timezone.utc) #change timezone as utc to compare
    post.status = status_at(current_time, post_expiry_time)  
    reaction_counts = return_reaction_counts(db, post.post_id)
    post.like_count = reaction_counts.get("like_count")
    post.dislike_count = reaction_counts.get("dislike_count")
    db.commit()
    return post

def db_query_topics_posts(db, topic, current_time, status):
    
     # to be used on the url status filters to show post per status, but all with no status
    if   status == "Live":
        time_condition = current_time.replace(tzinfo=None) < models.Post.expiry_timestamp # .replace(tzinfo=None) because we compare to a  sqlalchemy table column in filter clause
    elif status == "Expired":
        time_condition = current_time.replace(tzinfo=None) >= models.Post.expiry_timestamp 
    elif status is None:
        time_condition = true()

    # to be used on the url topic filters to show post per topic, but all with no topic
    if topic is not None:
        topic_condition = models.Topic.topic_name == topic
    elif topic is None:
        topic_condition = true()

    select_statement = select(models.Topic.post_id).where(topic_condition)
    post_ids = db.scalars(select_statement).all()

    for post_id in post_ids:
        db_query_post(db, post_id, current_time)

    topics_posts = db.query(models.Topic, models.Post).join(models.Post, models.Topic.post_id==models.Post.post_id).filter(time_condition, topic_condition ).all()

    return topics_posts

