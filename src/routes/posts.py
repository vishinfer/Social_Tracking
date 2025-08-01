from flask import Blueprint, request, jsonify
from src.models.user import db, User
from src.models.post import Post, UserProfile
from src.utils.social_scraper import get_social_scraper
from datetime import datetime, date
import json

posts_bp = Blueprint('posts', __name__)

@posts_bp.route('/posts', methods=['GET'])
def get_posts():
    """Get all posts for a user"""
    user_id = request.args.get('user_id', 1)  # Default to user 1 for demo
    posts = Post.query.filter_by(user_id=user_id).order_by(Post.post_date.desc()).all()
    return jsonify([post.to_dict() for post in posts])

@posts_bp.route('/posts', methods=['POST'])
def add_post():
    """Add a new post by URL"""
    data = request.get_json()
    post_url = data.get("post_url")
    content = data.get("content")
    platform = data.get("platform")
    likes = data.get("likes")
    comments = data.get("comments")
    shares = data.get("shares")
    views = data.get("views")
    user_id = data.get("user_id", 1)  # Default to user 1 for demo

    if not all([post_url, content, platform, likes is not None, comments is not None, shares is not None, views is not None]):
        return jsonify({"error": "All fields (URL, content, platform, likes, comments, shares, views) are required"}), 400

    # Check if post already exists
    existing_post = Post.query.filter_by(post_url=post_url, user_id=user_id).first()
    if existing_post:
        return jsonify({"error": "Post already tracked"}), 400

    # Create new post with manual data
    new_post = Post(
        user_id=user_id,
        platform=platform,
        post_url=post_url,
        content=content,
        post_date=date.today(),
        likes=likes,
        comments=comments,
        shares=shares,
        views=views,
        reach=views, # Assuming reach is same as views for manual input
        image_url=None # No image URL for manual input
    )

    db.session.add(new_post)
    db.session.commit()

    return jsonify(new_post.to_dict()), 201

@posts_bp.route('/posts/<int:post_id>/refresh', methods=['POST'])
def refresh_post_metrics(post_id):
    """Refresh metrics for a specific post"""
    post = Post.query.get_or_404(post_id)
    
    # For manual input, refresh means re-fetching from DB, not scraping
    # No changes needed as data is manually entered
    return jsonify(post.to_dict())

@posts_bp.route('/heatmap', methods=['GET'])
def get_heatmap_data():
    """Get heatmap data for contribution graph"""
    user_id = request.args.get('user_id', 1)
    year = request.args.get('year', datetime.now().year)
    
    posts = Post.query.filter_by(user_id=user_id).filter(
        db.extract('year', Post.post_date) == year
    ).all()
    
    heatmap_data = {}
    for post in posts:
        date_str = post.post_date.isoformat()
        if date_str not in heatmap_data:
            heatmap_data[date_str] = {
                'date': date_str,
                'platforms': [],
                'count': 0,
                'total_engagement': 0
            }
        
        if post.platform not in heatmap_data[date_str]['platforms']:
            heatmap_data[date_str]['platforms'].append(post.platform)
        heatmap_data[date_str]['count'] += 1
        heatmap_data[date_str]['total_engagement'] += (post.likes + post.comments + post.shares)
    
    return jsonify(list(heatmap_data.values()))

@posts_bp.route('/profile', methods=['GET'])
def get_user_profile():
    """Get user profile"""
    user_id = request.args.get('user_id', 1)
    profile = UserProfile.query.filter_by(user_id=user_id).first()
    
    if not profile:
        # Create default profile
        profile = UserProfile(
            user_id=user_id,
            name="Social Media Creator",
            bio="Building in public and sharing my journey across platforms 🚀",
            skills='["React", "Python", "Flask", "JavaScript", "Web Development", "Social Media", "Content Creation"]',
            avatar_url="https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face"
        )
        db.session.add(profile)
        db.session.commit()
    
    return jsonify(profile.to_dict())

@posts_bp.route('/profile', methods=['PUT'])
def update_user_profile():
    """Update user profile"""
    user_id = request.args.get('user_id', 1)
    data = request.get_json()
    
    profile = UserProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        profile = UserProfile(user_id=user_id)
        db.session.add(profile)
    
    # Update profile fields
    if 'name' in data:
        profile.name = data['name']
    if 'avatar_url' in data:
        profile.avatar_url = data['avatar_url']
    if 'bio' in data:
        profile.bio = data['bio']
    if 'skills' in data:
        profile.skills = json.dumps(data['skills']) if isinstance(data['skills'], list) else data['skills']
    if 'twitter_handle' in data:
        profile.twitter_handle = data['twitter_handle']
    if 'bluesky_handle' in data:
        profile.bluesky_handle = data['bluesky_handle']
    if 'linkedin_handle' in data:
        profile.linkedin_handle = data['linkedin_handle']
    
    db.session.commit()
    return jsonify(profile.to_dict())

@posts_bp.route('/analytics', methods=['GET'])
def get_analytics():
    """Get analytics overview"""
    user_id = request.args.get('user_id', 1)
    
    posts = Post.query.filter_by(user_id=user_id).all()
    
    if not posts:
        return jsonify({
            'total_posts': 0,
            'total_likes': 0,
            'total_views': 0,
            'total_engagement': 0,
            'avg_engagement_rate': 0,
            'platform_breakdown': {},
            'recent_growth': 0
        })
    
    total_likes = sum(post.likes for post in posts)
    total_views = sum(post.views for post in posts)
    total_engagement = sum(post.likes + post.comments + post.shares for post in posts)
    
    platform_breakdown = {}
    for post in posts:
        if post.platform not in platform_breakdown:
            platform_breakdown[post.platform] = {
                'posts': 0,
                'likes': 0,
                'views': 0,
                'engagement': 0
            }
        platform_breakdown[post.platform]['posts'] += 1
        platform_breakdown[post.platform]['likes'] += post.likes
        platform_breakdown[post.platform]['views'] += post.views
        platform_breakdown[post.platform]['engagement'] += (post.likes + post.comments + post.shares)
    
    avg_engagement_rate = (total_engagement / total_views * 100) if total_views > 0 else 0
    
    # Calculate recent growth (last 7 days vs previous 7 days)
    from datetime import timedelta
    recent_date = date.today() - timedelta(days=7)
    previous_date = date.today() - timedelta(days=14)
    
    recent_posts = [p for p in posts if p.post_date >= recent_date]
    previous_posts = [p for p in posts if previous_date <= p.post_date < recent_date]
    
    recent_engagement = sum(p.likes + p.comments + p.shares for p in recent_posts)
    previous_engagement = sum(p.likes + p.comments + p.shares for p in previous_posts)
    
    recent_growth = 0
    if previous_engagement > 0:
        recent_growth = ((recent_engagement - previous_engagement) / previous_engagement) * 100
    
    return jsonify({
        'total_posts': len(posts),
        'total_likes': total_likes,
        'total_views': total_views,
        'total_engagement': total_engagement,
        'avg_engagement_rate': round(avg_engagement_rate, 2),
        'platform_breakdown': platform_breakdown,
        'recent_growth': round(recent_growth, 1)
    })

