from fastapi import APIRouter, Depends, HTTPException
from ..models import Usuario
from sqlalchemy.orm import Session
from ..schemas import UsuarioCreate, UsuarioResponse, LoginUsuario
from ..dependencies import get_db, verificar_token
from ..main import pwd_context, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_KEY
from jose import jwt, JWTError
from datetime import timedelta, datetime, timezone
from fastapi.security import OAuth2PasswordRequestForm

auth_router = APIRouter(prefix="/auth", tags=["auth"])

def criar_token(id_usuario, duracao_token= timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)):
    data_expiracao = datetime.now(timezone.utc) + duracao_token
    dict_info = {"sub": str(id_usuario), "exp": data_expiracao}
    #sub é o parametro do JWT para nomear o id do usuário
    jwt_codificado=jwt.encode(dict_info, SECRET_KEY, algorithm=ALGORITHM)
    return jwt_codificado


def autenticar_usuario(user: LoginUsuario, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == user.email).first()

    if not usuario:
        return False
    if not pwd_context.verify(user.senha, usuario.senha):
        return False
    return usuario

@auth_router.get("/mostrar-todos", response_model=list[UsuarioResponse])
async def mostrar_todos_usuarios(db: Session = Depends(get_db), user: Usuario=Depends(verificar_token)):
    usuario = db.query(Usuario).all()
    if not user.admin:
        raise HTTPException(status_code=403, detail="Usuário não autorizado!")
    return usuario
    
@auth_router.get("/mostrar-usuario", response_model=UsuarioResponse)
async def mostrar_usuario(user:Usuario=Depends(verificar_token)):
    return user

@auth_router.post("/criar_conta", response_model=UsuarioResponse)
async def criar_conta(user: UsuarioCreate, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == user.email).first()
    if usuario:
        raise HTTPException(status_code=409, detail="Já existe um usuário com esse email")
    senha_criptografada = pwd_context.hash(user.senha)
    novo_usuario = Usuario(
        nome = user.nome,
        email = user.email,
        senha = senha_criptografada
    )
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)
    return novo_usuario

#vai gerar o JWT(Json Web Token)
@auth_router.post("/login")
async def login(user: LoginUsuario, db: Session= Depends(get_db)):
    usuario = autenticar_usuario(
        user, 
        db
        )
    if not usuario:
        raise HTTPException(status_code=401, detail="Usuário não encontrado ou senha inválida")
    else:
        access_token = criar_token(usuario.id)
        refresh_token = criar_token(usuario.id, duracao_token=timedelta(days=7))
        return {"access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "Bearer"}

@auth_router.post("/login-form")
async def login_form(formulario: OAuth2PasswordRequestForm = Depends(), db: Session= Depends(get_db)):
    dados_login = LoginUsuario(
        email = formulario.username,
        senha = formulario.password
    )
    usuario = autenticar_usuario(
        #dentro do Swagger o Authorization tem um formulário com username e password
        dados_login,
        db
        )
    if not usuario:
        raise HTTPException(status_code=401, detail="Usuário não encontrado ou senha inválida")
    access_token = criar_token(usuario.id)
    return {"access_token": access_token,
            "token_type": "Bearer"}

@auth_router.get("/refresh")
async def user_refresh_token(usuario= Depends(verificar_token)):
    #verifica se o token é válido
    #extrai o ID
    access_token = criar_token(usuario.id)
    return {
        "access_token": access_token,
        "token_type": "Bearer"
    }

@auth_router.put("/tornar_admin/{id}")
async def tornar_admin(id: int, db: Session=Depends(get_db), usuario = Depends(verificar_token)):
    if not usuario.admin:
        raise HTTPException(status_code=403, detail="Apenas admins podem realizar essa ação")
    usuario_alvo = db.query(Usuario).filter(Usuario.id==id).first()
    if not usuario_alvo:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    usuario_alvo.admin = True
    db.commit()
    return {"mensagem": "Admin criado com sucesso!"}