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

def db_query_posts_with_topics(db, topic, current_time, status, post_id=None):

    ## For URL Status Filters:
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

    if post_id is not None:
        post_id_condition = models.Topic.post_id == post_id
    elif post_id is None:
        post_id_condition = true()



    ## post_ids with topic condition 
    topic_or_post_condition_statement = select(models.Topic.post_id).where(topic_condition, post_id_condition)
    # deduplicate in case 2 post_ids with topic None
    post_ids_n_selected_topic = set(db.scalars(topic_or_post_condition_statement).all()) # 1) post_ids for the selected topics in URL

    for pst_id in post_ids_n_selected_topic:
        db_query_post(db, pst_id, current_time) # this is to update the table


# For topics:
    # Get post_id and topic: -- This time we pick post_ids without topic condition to show ALL TOPICS for each post_id, filtered for relevant post_ids

    topic_condition_post_n_topic_ids_statement = select(models.Topic.post_id, models.Topic.topic_name).where(models.Topic.post_id.in_(post_ids_n_selected_topic))

    topic_rows = db.execute(topic_condition_post_n_topic_ids_statement).all()

    post_id_topic_dictionary = {}
    for pst_id, topic_name in topic_rows:
        if pst_id not in post_id_topic_dictionary:
            post_id_topic_dictionary[pst_id]=[]  
        post_id_topic_dictionary[pst_id].append(topic_name)    # get post_ids and all relevant topics of them ( the post_ids have been filtered for a single)

# For Comments:

    topic_condition_post_n_comments_statement = select(models.Comment).where(models.Comment.post_id.in_(post_ids_n_selected_topic))

    comment_rows = db.scalars(topic_condition_post_n_comments_statement).all()

    post_id_comment_dictionary = {}
    for comment in comment_rows:
        if comment.post_id not in post_id_comment_dictionary:
            post_id_comment_dictionary[comment.post_id]=[]
        post_id_comment_dictionary[comment.post_id].append(comment)

# For Posts + Add topics to posts
    # Get post_id and post:  
    condition_statement = select(models.Post).where(models.Post.post_id.in_(post_ids_n_selected_topic),time_condition)
    posts_for_selected_topic_status = db.scalars(condition_statement).all() # get posts for 1) post_ids for the selected topics in URL + 2) selected status of expiry

    # Add to each post topic details and comment details:
    for pst in posts_for_selected_topic_status:

        pst.topics = []
        topics_for_post = post_id_topic_dictionary[pst.post_id] # Add topics to Posts
        pst.topics.extend(topics_for_post) 

        pst.comments= []
        if pst.post_id in post_id_comment_dictionary:
            comment_data_for_post = post_id_comment_dictionary[pst.post_id] # Add comment_data to Posts
            pst.comments.extend(comment_data_for_post)

    return posts_for_selected_topic_status

