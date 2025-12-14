from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.services.page_service import PageService
from app.schemas.post import PostListResponse, PostResponse
from app.models.post import Post
from app.models.page import Page
from app.models.comment import Comment
import math

router = APIRouter()


@router.get("/{page_id}/recent", response_model=PostListResponse)
def get_recent_posts(
    page_id: str,
    limit: int = Query(15, ge=1, le=25, description="Number of recent posts"),
    db: Session = Depends(get_db)
):
    """
    Get recent 10-15 posts of a page
    """
    try:
        service = PageService(db)
        posts = service.get_recent_posts(page_id, limit=limit)
        
        # Load comments for each post using eager loading
        if posts:
            posts_with_comments = db.query(Post).filter(
                Post.id.in_([p.id for p in posts])
            ).options(joinedload(Post.comments).joinedload(Comment.author)).all()
        else:
            posts_with_comments = []
        
        # Create a mapping for quick lookup
        posts_dict = {p.id: p for p in posts_with_comments}
        
        # Load comments for each post
        post_responses = []
        for post in posts:
            # Use the post with loaded comments if available
            post_with_comments = posts_dict.get(post.id, post)
            post_dict = {
                "id": post.id,
                "page_id": post.page_id,
                "linkedin_post_id": post.linkedin_post_id,
                "content": post.content,
                "post_url": post.post_url,
                "image_url": post.image_url,
                "like_count": post.like_count,
                "comment_count": post.comment_count,
                "share_count": post.share_count,
                "posted_at": post.posted_at,
                "created_at": post.created_at,
                "comments": []
            }
            
            # Load comments with authors
            if post_with_comments.comments:
                from app.schemas.comment import CommentResponse
                for comment in post_with_comments.comments:
                    comment_dict = {
                        "id": comment.id,
                        "post_id": comment.post_id,
                        "author_id": comment.author_id,
                        "linkedin_comment_id": comment.linkedin_comment_id,
                        "content": comment.content,
                        "like_count": comment.like_count,
                        "created_at": comment.created_at,
                    }
                    if comment.author:
                        comment_dict["author"] = {
                            "name": comment.author.name,
                            "profile_url": comment.author.profile_url
                        }
                    post_dict["comments"].append(CommentResponse(**comment_dict))
            
            post_responses.append(PostResponse(**post_dict))
        
        return PostListResponse(
            items=post_responses,
            total=len(posts),
            page=1,
            page_size=limit,
            total_pages=1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching posts: {str(e)}")

