"""Configuration loaded from environment variables (never commit real secrets)."""

import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-change-me-in-production")
    REVIEWER_PASSCODE = os.environ.get("REVIEWER_PASSCODE", "campus-admin-demo")
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "campusfind.db"),
    )
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
