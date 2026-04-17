# Create your configuration file here
# Config class with SECRET_KEY, MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE, MYSQL_PORT
# Or DATABASE_URI (mysql+pymysql://user:pass@host:port/db)
# See README.md for complete code
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    MYSQL_HOST = os.environ.get('MYSQL_HOST')
    MYSQL_USER = os.environ.get('MYSQL_USER')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD')
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT')) 
    SECRET_KEY = os.environ.get('SECRET_KEY')
    