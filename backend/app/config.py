import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ------------------------------------------------------------------ Flask
    SECRET_KEY = os.environ["SECRET_KEY"]
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    # ---------------------------------------------------------- PostgreSQL URI
    # Format: postgresql+psycopg2://user:password@host:port/dbname
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,           # detect stale connections
        "pool_recycle": 1800,            # recycle connections every 30 min
        "connect_args": {
            "options": "-c timezone=UTC"
        },
    }

    # --------------------------------------------------------------- JWT Setup
    JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
    JWT_ACCESS_TOKEN_EXPIRES_SECONDS  = int(os.getenv("JWT_ACCESS_EXPIRES",  "900"))   # 15 min
    JWT_REFRESH_TOKEN_EXPIRES_SECONDS = int(os.getenv("JWT_REFRESH_EXPIRES", "604800")) # 7 days
    JWT_ALGORITHM = "HS256"

    # --------------------------------------------------------------- CORS
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_map = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
}

def get_config():
    env = os.getenv("FLASK_ENV", "development")
    return config_map.get(env, DevelopmentConfig)
