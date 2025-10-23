from app.extensions import db
from datetime import datetime
import enum


class TaskStatus(enum.Enum):
    pending = "待发送"
    running = "发送中"
    completed = "已完成"


class EmailTask(db.Model):
    __tablename__ = 'email_task'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # 任务名称
    subject = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    tag_filter = db.Column(db.String(255))  # 目标客户标签
    total_count = db.Column(db.Integer, default=0)
    success_count = db.Column(db.Integer, default=0)
    fail_count = db.Column(db.Integer, default=0)
    status = db.Column(db.Enum(TaskStatus), default=TaskStatus.pending)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<EmailTask {self.name}>"
