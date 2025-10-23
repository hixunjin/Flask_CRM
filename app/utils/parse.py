from app.models.customer import Tag
from app.extensions import db

def parse_tags(tags_str: str):
    """
    解析字符串为标签名列表。
    示例："上海客户,VIP客户" -> ["上海客户", "VIP客户"]
    """
    if not tags_str:
        return []
    return [t.strip() for t in tags_str.split(",") if t.strip()]


def join_tags(tags):
    """
    将 Tag 模型列表拼接为字符串。
    示例：[Tag(name="上海客户"), Tag(name="VIP客户")] -> "上海客户,VIP客户"
    """
    if not tags:
        return ""
    return ",".join([t.name for t in tags])
