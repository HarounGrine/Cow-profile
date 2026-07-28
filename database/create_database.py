from database.database import Base, engine

import database.tables  

Base.metadata.create_all(bind=engine)

print("Database created successfully!")