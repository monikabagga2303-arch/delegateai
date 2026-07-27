from pymongo import MongoClient
from config import MONGODB_URI

try:
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    print(client.admin.command("ping"))
    print("Connected!")
except Exception as e:
    print(type(e).__name__)
    print(e)