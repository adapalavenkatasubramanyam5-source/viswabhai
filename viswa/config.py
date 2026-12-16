import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'local-only-change-this-secret')
    DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.getenv('COOKIE_SECURE', '0') == '1'
    DATABASE_BACKEND = os.getenv('DATABASE_BACKEND', 'sqlite')
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///bloodbridge.db')

