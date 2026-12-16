# Some functions which use database models and are used by multiple files

from sqlalchemy.orm import Session
from sqlalchemy import true
from datetime import datetime, timezone
import models


def return_reaction_counts(db, post_id):
    like_count = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.value == "like").count()
    dislike_count = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.value == "dislike").count()

    reaction_counts = {"like_count": like_count , "dislike_count": dislike_count }

    return(reaction_counts)

def db_query_topics_posts(db, topic, current_time, status):
    
     # to be used on the url status filters to show post per status, but all with no status
    if   status == "Live":
        time_condition = current_time < models.Post.expiry_timestamp
    elif status == "Expired":
        time_condition = current_time >= models.Post.expiry_timestamp 
    elif status is None:
        time_condition = true()

    # to be used on the url topic filters to show post per topic, but all with no topic
    if topic is not None:
        topic_condition = models.Topic.topic_name == topic
    elif topic is None:
        topic_condition = true()

    topics_posts = db.query(models.Topic, models.Post).join(models.Post, models.Topic.post_id==models.Post.post_id).filter(time_condition, topic_condition ).all()
    return topics_posts