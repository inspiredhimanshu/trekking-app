from flask import Flask
from application.database import db
from application.models import *
from application.security import jwt
from application.config import LocalDevelopmentConfig
from flask_cors import CORS
from flask_caching import Cache
from application.celery_worker import make_celery

app = None
celery = None
cache = Cache()

def create_app():
    global celery
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    celery = make_celery(app)
    cache.init_app(app)
    
    app.app_context().push()
    return app


app = create_app()
from application.routes import *

if __name__ == "__main__":
    db.create_all()
    admin = User.query.filter_by(email='admin@example.com').first()
    
    if not admin:
        # pyrefly: ignore [unexpected-keyword]
        db.session.add(User(email='admin@example.com', password="password", role="Admin", name="Admin", status=True))
        db.session.commit()
    
    app.run(debug=True)