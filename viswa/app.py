from flask import Flask
from flask_wtf.csrf import CSRFProtect
from config import Config
from services.store import init_store
from routes.auth import auth_bp
from routes.core import core_bp

def create_app():
    app=Flask(__name__); app.config.from_object(Config); CSRFProtect(app); init_store(app)
    app.register_blueprint(auth_bp); app.register_blueprint(core_bp)
    return app
app=create_app()
if __name__=='__main__': app.run(debug=app.config['DEBUG'])
