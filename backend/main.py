from flask import Flask
from flask_cors import CORS
from routes import routes
from db import db

def create_app():
    app = Flask(__name__)
    CORS(app) # wrap app in CORS to allow requests from frontend to backend

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydatabase.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False 

    db.init_app(app)
    app.register_blueprint(routes)

    return app

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(host="127.0.0.1", port=5000, debug=True)
