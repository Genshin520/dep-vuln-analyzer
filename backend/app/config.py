import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "thesis-demo-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///analysis.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False
