from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import pages, posts, followers
from app.core.config import settings
from app.core.logging_config import logging

app = FastAPI(
    title="LinkedIn Insights Microservice",
    description="A microservice for scraping and managing LinkedIn page insights",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pages.router, prefix="/api/v1/pages", tags=["Pages"])
app.include_router(posts.router, prefix="/api/v1/posts", tags=["Posts"])
app.include_router(followers.router, prefix="/api/v1/followers", tags=["Followers"])


@app.get("/")
def root():
    return {"message": "LinkedIn Insights Microservice API", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

