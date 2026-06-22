from fastapi import FastAPI
from passlib.context import CryptContext
import os
from dotenv import load_dotenv
from fastapi.security import OAuth2PasswordBearer

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

app = FastAPI()

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth2_schema= OAuth2PasswordBearer(tokenUrl = "auth/login-form")

def hash_senha(senha: str) -> str:
    return pwd_context.hash(senha)

def verificar_senha(senha: str, hash: str) -> bool:
    return pwd_context.verify(senha,hash)

from app.auth.auth_routes import auth_router
from app.auth.order_routes import order_router

app.include_router(auth_router)
app.include_router(order_router)