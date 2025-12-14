from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CommentResponse(BaseModel):
    id: int
    post_id: int
    author_id: Optional[int]
    linkedin_comment_id: Optional[str]
    content: str
    like_count: int
    created_at: datetime
    author: Optional[dict] = None
    
    class Config:
        from_attributes = True


