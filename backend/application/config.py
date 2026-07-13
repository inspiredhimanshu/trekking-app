import datetime

class Config():
    DEBUG = False
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    
class LocalDevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.sqlite3'
    JWT_SECRET_KEY = 'iska-booska-maukaar-tool'
    JWT_ACCESS_TOKEN_EXPIRES = datetime.timedelta(days=30)
    CELERY_BROKER_URL = "redis://127.0.0.1:6379/1"
    CELERY_RESULT_BACKEND = "redis://127.0.0.1:6379/2"
    
    # Caching
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_HOST = "127.0.0.1"
    CACHE_REDIS_PORT = 6379
    CACHE_REDIS_DB = 3 # Use DB 3 for caching to separate it from Celery
    CACHE_DEFAULT_TIMEOUT = 300 # Default timeout of 5 minutes