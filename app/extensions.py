#这个文件进行初始化拓展

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()


#登录相关的拓展
login_manager = LoginManager()
login_manager.login_view = 'user.login'
login_manager.login_message = '请先登录'

