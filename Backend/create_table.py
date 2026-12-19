from database_connection import engine , Base
from model import User

Base.metadata.create_all(bind=engine)
print("table are created") 