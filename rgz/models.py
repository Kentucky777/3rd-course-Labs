from datetime import datetime
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class RgzUser(db.Model, UserMixin):
    __tablename__ = 'rgz_users'

    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(50), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    avatar = db.Column(db.String(255), nullable=False, default='avatars/avatar1.svg')
    about = db.Column(db.Text, nullable=True, default='')
    is_admin = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)


class RgzAd(db.Model):
    __tablename__ = 'rgz_ads'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('rgz_users.id', ondelete='CASCADE'),
        nullable=False,
    )
    title = db.Column(db.String(120), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    updated_at = db.Column(db.DateTime, nullable=True)

    author = db.relationship(
        'RgzUser',
        backref=db.backref('ads', cascade='all, delete-orphan', passive_deletes=True),
    )
