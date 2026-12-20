# The application is run either through main or, for testing purposes, through conftest. 
from fastapi import FastAPI
from endpoints import topics, posts, health, auth
import models
from database import engine

def create_app (db_engine=engine):

    # Create tables if they dont exist.
    models.Base.metadata.create_all(bind=db_engine)

    app = FastAPI()

    app.include_router(topics.router, prefix="/topics")
    app.include_router(posts.router, prefix="/posts")
    app.include_router(health.router, prefix="/health")
    app.include_router(auth.router, prefix="/auth")

    return app

