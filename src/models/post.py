from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    platform = db.Column(db.String(20), nullable=False)  # 'twitter', 'bluesky', 'linkedin'
    post_url = db.Column(db.String(500), nullable=False)
    content = db.Column(db.Text)
    post_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Engagement metrics
    likes = db.Column(db.Integer, default=0)
    comments = db.Column(db.Integer, default=0)
    shares = db.Column(db.Integer, default=0)
    views = db.Column(db.Integer, default=0)
    reach = db.Column(db.Integer, default=0)
    
    # Post media
    image_url = db.Column(db.String(500))
    
    def __repr__(self):
        return f'<Post {self.platform} - {self.post_date}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'platform': self.platform,
            'post_url': self.post_url,
            'content': self.content,
            'post_date': self.post_date.isoformat() if self.post_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'likes': self.likes,
            'comments': self.comments,
            'shares': self.shares,
            'views': self.views,
            'reach': self.reach,
            'image_url': self.image_url
        }

class UserProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    name = db.Column(db.String(100))
    avatar_url = db.Column(db.String(500))
    bio = db.Column(db.Text)
    skills = db.Column(db.Text)  # JSON string of skills array
    
    # Social media handles
    twitter_handle = db.Column(db.String(50))
    bluesky_handle = db.Column(db.String(50))
    linkedin_handle = db.Column(db.String(50))
    
    def __repr__(self):
        return f'<UserProfile {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'avatar_url': self.avatar_url,
            'bio': self.bio,
            'skills': self.skills,
            'twitter_handle': self.twitter_handle,
            'bluesky_handle': self.bluesky_handle,
            'linkedin_handle': self.linkedin_handle
        }

