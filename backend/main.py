from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import auth
import contacts
import models
from database import Base, engine

# Creates the SQLite tables on startup if they do not exist yet.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Contact Management API", version="1.0.0")

# CORS: lets the Flutter app (and Swagger / web clients) call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(contacts.router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Contact Management API is running"}
