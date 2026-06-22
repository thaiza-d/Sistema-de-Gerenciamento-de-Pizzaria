from .models import Usuario
from .main import pwd_context
from .database import SessionLocal
import os
from dotenv import load_dotenv

load_dotenv()


def criar_admin():
    db = SessionLocal()
    admin_existente = db.query(Usuario).filter(Usuario.admin == True).first()
    if admin_existente:
        print("Usuário já existente!")
        return
    
    admin = Usuario(
        nome="Admin",
        email=os.getenv("ADMIN_EMAIL"),
        senha=pwd_context.hash(os.getenv("ADMIN_SENHA")),
        ativo=True,
        admin=True
        )
    
    db.add(admin)
    db.commit()
    print(f"Admin criado: {admin.email}")
    db.close()

if __name__== "__main__":
    criar_admin()
