from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = 'users'


    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(300), unique=True, nullable=False)
    email = db.Column(db.String(300), unique=True, nullable=True)
    password_hash = db.Column(db.String(300), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    #对密码进行加密
    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    #验证密码
    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


    # Flask-Login 需要的方法由 UserMixin 提供（is_authenticated, get_id 等）


    def to_dict(self):
        return {
        'id': self.id,
        'username': self.username,
        'email': self.email,
        'is_admin': self.is_admin,
        'created_at': self.created_at.isoformat() if self.created_at else None,
        }