from database_connection import engine , Base
from model import User , Video

Base.metadata.create_all(bind=engine)
print("table are created") 