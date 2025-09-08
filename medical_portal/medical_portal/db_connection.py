from pymongo import MongoClient
import os

db_url = os.getenv("DATABASE_URL")
def get_db():
    client = MongoClient(db_url)
    db = client['test_mongo']
    return db
    