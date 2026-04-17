# Create your configuration file here
# Config class with SECRET_KEY, DEBUG from .env
# See README.md for complete code
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration class."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'secret-key-oi-oi')
    DEBUG = os.environ.get('DEBUG', 'True')