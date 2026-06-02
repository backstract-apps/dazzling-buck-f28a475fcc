

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-b39189e40ea64ab78f559a08ac5c37a7-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAzODQ2MDUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4NzMxLTFjMDEtN2NhMy1iYmJiLWY4NGUyZDQzOThmZiJdfSwicnciOnsibnMiOlsiMDE5ZTg3MzEtMWMwMS03Y2EzLWJiYmItZjg0ZTJkNDM5OGZmIl19fSwicmlkIjoiNDRiNGExN2YtNGJlOS00MDU2LThiNjEtM2I3NmU4ZTBmZTczIn0.hY2ZznHvjrIxxHcsS7dUG4Ubeh67wJv4AxS5xINrIpVPoct98Y_1CMOMUJ2ORDikXIs6hp5In9go-5mopyZfCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

