from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth_router, documents_router, chat_router
from app.graphql_schema import graphql_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FundDocs AI", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before a real submission if you want, fine for a demo
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(documents_router.router)
app.include_router(chat_router.router)
app.include_router(graphql_router, prefix="/graphql")


@app.get("/")
def health_check():
    return {"status": "ok", "service": "FundDocs AI backend"}
