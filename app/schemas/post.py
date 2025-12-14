from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.schemas.comment import CommentResponse


class PostResponse(BaseModel):
    id: int
    page_id: int
    linkedin_post_id: Optional[str]
    content: Optional[str]
    post_url: Optional[str]
    image_url: Optional[str]
    like_count: int
    comment_count: int
    share_count: int
    posted_at: Optional[datetime]
    created_at: datetime
    comments: Optional[List[CommentResponse]] = []
    
    class Config:
        from_attributes = True


class PostListResponse(BaseModel):
    items: List[PostResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


