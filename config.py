#项目配置

import os


#根路径
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


#Flask配置一般是通过  Config 类进行配置


class Config:
    SECRET_KEY = "16b83ea408f1e502cd45fc4130719ec1723037b9bfbb6c63f8f6d476aa250206"  #密钥，了解下这个密钥如何生成
    # MySQL数据库连接配置
    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://root:As20010504@localhost:3306/flask?charset=utf8mb4"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

