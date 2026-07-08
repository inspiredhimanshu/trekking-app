import datetime

class Config():
    DEBUG = False
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    
class LocalDevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.sqlite3'
    JWT_SECRET_KEY = 'iska-booska-maukaar-tool'
    JWT_ACCESS_TOKEN_EXPIRES = datetime.timedelta(days=30)