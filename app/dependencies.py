from .database import SessionLocal
from sqlalchemy.orm import Session
from fastapi import Depends
from .models import Usuario
from fastapi import Depends, HTTPException
from jose import jwt, JWTError
from .main import SECRET_KEY, ALGORITHM, oauth2_schema

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verificar_token(token: str = Depends(oauth2_schema),db: Session=Depends(get_db)):
    try:
        dic_info= jwt.decode(
            token, 
            SECRET_KEY, 
            algorithms=[ALGORITHM]) #vai dar um dicionario
        id_usuario = int(dic_info.get("sub")) #.get não dá erro se não encontrar o usuário
    except JWTError:
        raise HTTPException(status_code=401, detail="Acesso Negado: Verifique a validade do token")
    usuario = db.query(Usuario).filter(Usuario.id ==id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=401, detail="Acesso inválido")
    return usuario
