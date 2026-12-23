from . import db
from flask_login import UserMixin
from datetime import datetime

class users(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key = True)
    login = db.Column(db.String(30), nullable = False, unique = True)
    password = db.Column(db.String(162), nullable = False)
class articles(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    login_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    title = db.Column(db.String(50), nullable = False)
    article_text = db.Column(db.Text, nullable = False)
    is_favorite = db.Column(db.Boolean)
    is_public = db.Column(db.Boolean)
    likes = db.Column(db.Integer)

class Logs(db.Model):
    __tablename__ = 'Logs'

    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(255), nullable=False)
    action = db.Column(db.String(50), nullable=False)
    action_time = db.Column(db.DateTime, nullable=False, default=datetime.now)


class garlands(db.Model):
    __tablename__ = 'garlands'

    id = db.Column(db.Integer, primary_key=True)
    login_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(80), nullable=False)
    bulbs_count = db.Column(db.Integer, nullable=False)
    color_scheme = db.Column(db.String(40), nullable=False)
    description = db.Column(db.Text, nullable=False)
    is_public = db.Column(db.Boolean, nullable=False, default=True)

    user = db.relationship('users', backref='garlands')