from sqlalchemy import Column, Integer, String, Text, DateTime, BigInteger
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Page(Base):
    __tablename__ = "pages"
    
    id = Column(Integer, primary_key=True, index=True)
    linkedin_id = Column(String(255), unique=True, index=True, nullable=False)
    page_id = Column(String(255), unique=True, index=True, nullable=False)  
    name = Column(String(500), nullable=False)
    url = Column(String(1000), nullable=False)
    profile_picture_url = Column(String(1000))
    description = Column(Text)
    website = Column(String(500))
    industry = Column(String(255))
    total_followers = Column(BigInteger, default=0)
    head_count = Column(Integer)
    specialities = Column(Text)  
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    posts = relationship("Post", back_populates="page", cascade="all, delete-orphan")
    employees = relationship("SocialMediaUser", back_populates="page", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Page(id={self.id}, name='{self.name}', page_id='{self.page_id}')>"


