from flask import Flask
from application.database import db
from application.models import *
from application.security import jwt
from application.config import LocalDevelopmentConfig

app = None

def create_app():
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)
    db.init_app(app)
    jwt.init_app(app)
    app.app_context().push()
    return app


app = create_app()
from application.routes import *

if __name__ == "__main__":
    admin = User.query.filter_by(username='Admin').first()
    
    if not admin:
        db.create_all()
        db.session.add(User(username='Admin', password="password", role="Admin"))
        db.session.commit()
    
    app.run(debug=True)