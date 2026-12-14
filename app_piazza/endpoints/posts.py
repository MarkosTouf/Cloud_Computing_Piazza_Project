
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db

from datetime import datetime, timezone

import models
import schemas


router = APIRouter()

def return_reaction_counts(db, post_id):
    like_count = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.value == "like").count()
    dislike_count = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.value == "dislike").count()

    reaction_counts = {"like_count": like_count , "dislike_count": dislike_count }

    return(reaction_counts)


# These endpoints will have prefix "posts":

@router.get("", status_code=200)          # "/posts" # Should return all posts.
def get_posts(db: Session = Depends(get_db)):
    posts = db.query(models.Post).all() # connect to database and get the latest posts in Post model ( posts table )

    for post in posts:
         
        post.status = "Live" if datetime.now(timezone.utc) < post.expiry_timestamp.replace(tzinfo=timezone.utc) else "Expired" #change timezone as utc to compare
        reaction_counts = return_reaction_counts(db, post.post_id)
        post.like_count = reaction_counts.get("like_count")
        post.dislike_count = reaction_counts.get("dislike_count")

    db.commit()

    return(posts)


@router.get("/{post_id}")   # "/posts/{post_id}" # Should return specific post.
def get_post_id( post_id: int, db: Session = Depends(get_db)):

    post = db.query(models.Post).filter(models.Post.post_id == post_id).first()    # brings the post with the post_id.

    post.status = "Live" if datetime.now(timezone.utc) < post.expiry_timestamp.replace(tzinfo=timezone.utc) else "Expired"  #change timezone as utc to compare

    reaction_counts = return_reaction_counts(db, post.post_id)
    post.like_count = reaction_counts.get("like_count")
    post.dislike_count = reaction_counts.get("dislike_count")

    db.commit()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found.")

    return(post)

@router.post("/", status_code = 201) # post request to -> "/posts/" , to create a post.

def create_post(post_data: schemas.PostCreate, db: Session = Depends(get_db)): # recheck later

    current_time = datetime.now(timezone.utc)

    post = models.Post(

        # author_id ?,
        title = post_data.title,
        content = post_data.body,
        creation_timestamp = current_time,
        expiry_timestamp = post_data.expires_at.astimezone(timezone.utc),
        
        
        status = "Live", # is just created, cannot be expired.
        like_count = 0,
        dislike_count = 0

    )

    db.add(post)
    db.flush()

## here I update the topics table


    for topic_name in post_data.topics:

        topic = models.Topic(
            post_id = post.post_id,
            topic_name = topic_name
            )
        
        db.add(topic)
        db.flush()
        

    db.commit()
    db.refresh(post)
    db.refresh(topic)

    return(post)


@router.post("/{post_id}/comments") # post request to -> "/posts/{post_id}/comments" , to create a comment.

def create_comment(post_id:int, comment_data: schemas.CommentCreate, db: Session = Depends(get_db)):

    current_time = datetime.now(timezone.utc)

    comment = models.Comment(

        post_id = post_id, # take from decorator - endpoint
        # author_id =  # from where - take from token
        content = comment_data.body,
        creation_timestamp = current_time

    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return(comment)

@router.put("/{post_id}/reaction")

def update_reaction(post_id:int, reaction_data: schemas.ReactionUpdate,  db: Session = Depends(get_db)):

    reaction = models.Reaction(

        value = reaction_data.value,
        post_id = post_id,  # take from decorator - endpoint
        # user_id # take from token
    )

    existing_reaction = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.user_id == user_id).first()

    if existing_reaction is not None:   # to replace like with dislike reaction and vice versa if existing
        db.delete(existing_reaction)
    
    db.add(reaction)

    db.commit()
    db.refresh(reaction)
    reaction_counts = return_reaction_counts(db, post_id)

    return reaction_counts




    







