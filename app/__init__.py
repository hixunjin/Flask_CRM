#初始化文件
from flask import Flask
from config import Config
from .extensions import db, migrate ,login_manager

#注册蓝图
from app.routers.user import user_bp
from app.routers.customer import customer_bp
from app.routers.mail import blacklist_bp
from app.routers.email_task import email_bp

#初始化
#这里是应用工厂，也相当于是一级URL
def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config') #加载配置文件

    db.init_app(app)  #初始化数据库
    migrate.init_app(app, db)  #初始化迁移工具


    #登录功能
    login_manager.init_app(app)

    #登录函数
    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    #导入模型(模型文件一定要在这里导入，才能创建成功)
    from app.models import user,customer,email_log,email_task

    #蓝图应用注册
    app.register_blueprint(user_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(blacklist_bp)
    app.register_blueprint(email_bp)


    # index 路由示例（主页）
    @app.route('/')
    def index():
        return '欢迎来到 Flask-CRM 示例（请登录）'


    return app


