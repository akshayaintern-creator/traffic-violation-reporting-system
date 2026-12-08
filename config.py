
import os

database_url = os.environ.get('DATABASE_URL')

# Normalize Render PostgreSQL URL for psycopg
if database_url:
    if database_url.startswith('postgres://'):
        database_url = database_url.replace(
            'postgres://', 'postgresql+psycopg://', 1
        )
    elif database_url.startswith('postgresql://'):
        database_url = database_url.replace(
            'postgresql://', 'postgresql+psycopg://', 1
        )

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY environment variable is required")

    SQLALCHEMY_DATABASE_URI = database_url or 'sqlite:///traffic_system.db'

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    UPLOAD_FOLDER = os.environ.get(
        'UPLOAD_FOLDER',
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'static',
            'uploads',
            'violations'
        )
    )

    WTF_CSRF_ENABLED = False

    SESSION_COOKIE_SAMESITE = 'None'
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SAMESITE = 'None'
    REMEMBER_COOKIE_SECURE = True
