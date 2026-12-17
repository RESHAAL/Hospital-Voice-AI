from backend.database.connection import engine, Base
from backend.database import models


def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("Hospital database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
