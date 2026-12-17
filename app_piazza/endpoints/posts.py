
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db

from datetime import datetime, timezone
from security import get_current_user 
from db_queries import return_reaction_counts, db_query_topics_posts, db_query_post
import models
import schemas


router = APIRouter(dependencies=[Depends(get_current_user)]) # it validates for existing, invalid, expired token and authenticated user


# These endpoints will have prefix "posts":

@router.get("", response_model = list[schemas.PostCreate_Response], status_code=200)  # "/posts" # Should return all posts.
def get_posts(topic: schemas.Valid_Topics|None=None, status: schemas.Valid_Status|None=None, db: Session = Depends(get_db)):

    current_time = datetime.now(timezone.utc).replace(tzinfo=None)

    topics_posts = db_query_topics_posts(db, topic, current_time, status) # may have duplicates if topic None

    distinct_posts = set()
    for topic_record, post in topics_posts:
        distinct_posts.add(post)
    
    # posts = db.query(models.Post).models.Post.all() # connect to database and get the latest posts in Post model ( posts table ) # previous logic without topic-status parameters

    for post in distinct_posts:         
        post.status = "Live" if datetime.now(timezone.utc) < post.expiry_timestamp.replace(tzinfo=timezone.utc) else "Expired" #change timezone as utc to compare
        reaction_counts = return_reaction_counts(db, post.post_id)
        post.like_count = reaction_counts.get("like_count")
        post.dislike_count = reaction_counts.get("dislike_count")

    db.commit()

    return(distinct_posts)


@router.get("/{post_id}", response_model =schemas.PostCreate_Response)   # "/posts/{post_id}" # Should return specific post.
def get_post_id( post_id: int, db: Session = Depends(get_db)):

    post = db_query_post(db,post_id)  

    return(post)

# POST a post

@router.post("", response_model=schemas.PostCreate_Response, status_code = 201) # post request to -> "/posts" , to create a post.

def create_post(post_data: schemas.PostCreate, db: Session = Depends(get_db), 
                current_user: models.User = Depends(get_current_user)): # recheck later

    current_time = datetime.now(timezone.utc)
    post_request_expiry_time = post_data.expires_at.astimezone(timezone.utc)

    if current_time >= post_request_expiry_time:
        raise HTTPException(status_code=422, detail="Cannot create post with past expiry time.")

    post = models.Post(
        author_id=current_user.user_id,
        title = post_data.title,
        content = post_data.body,
        creation_timestamp = current_time,
        expiry_timestamp = post_request_expiry_time,        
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


#Endpoint - Add Comments:

@router.post("/{post_id}/comments", response_model=schemas.CommentCreate_Response, status_code=201) # post request to -> "/posts/{post_id}/comments" , to create a comment.

def create_comment(post_id:int, comment_data: schemas.CommentCreate, db: Session = Depends(get_db)
                   , current_user: models.User = Depends(get_current_user)):

    post = db_query_post(db, post_id)

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found.")

    if post.status != "Live": # Cannot comment on expired post.
        raise HTTPException(status_code=409, detail="Post is expired.")

    current_time = datetime.now(timezone.utc)

    comment = models.Comment(
        post_id = post_id, # take from decorator - endpoint
        author_id =  current_user.user_id, # get_current_user takes user details take from token
        content = comment_data.body,
        creation_timestamp = current_time
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return(comment)


#Endpoint - Update Reactions:

@router.put("/{post_id}/reaction", response_model = schemas.ReactionCreate_Response)
def update_reaction(post_id:int, reaction_data: schemas.ReactionCreate,  db: Session = Depends(get_db),
                    current_user: models.User = Depends(get_current_user)):

    post = db_query_post(db, post_id)

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found.")

    if post.status != "Live": # Cannot react on expired post.
        raise HTTPException(status_code=409, detail="Post is expired.")

    if current_user.user_id == post.author_id:
        raise HTTPException(status_code=403, detail="User cannot react on own post.")

    reaction = models.Reaction(
        value = reaction_data.value,
        post_id = post_id,  # take from decorator - endpoint
        user_id = current_user.user_id # take from token
    )

    existing_reaction = db.query(models.Reaction).filter(models.Reaction.post_id == post_id, models.Reaction.user_id == current_user.user_id).first()

    if existing_reaction is not None:   # we ensure existing reaction deleted before update.
        db.delete(existing_reaction)
    
    db.add(reaction)

    db.commit()
    db.refresh(reaction)
    reaction_counts = return_reaction_counts(db, post_id)

    return reaction_counts




    







