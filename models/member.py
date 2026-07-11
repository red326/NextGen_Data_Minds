from . import db


class Member(db.Model):
    __tablename__ = 'members'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    avatar = db.Column(db.String(200), default='')
    status = db.Column(db.String(20), default='online')
    linkedin_url = db.Column(db.String(500), default='')
    github_url = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
