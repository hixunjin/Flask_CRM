#黑名单数据模型

from app.extensions import db
from datetime import datetime


class EmailBlacklist(db.Model):
    __tablename__ = 'email_blacklist'
    id = db.Column(db.Integer,primary_key=True)
    email = db.Column(db.String(255),nullable=False,unique=True,index=True)
    reason = db.Column(db.String(255))  #原因字段是可选的
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<EmaliBlacklist {self.email}>"




