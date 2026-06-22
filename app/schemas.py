from pydantic import BaseModel
from enum import Enum
from decimal import Decimal

class StatusEnum(str, Enum):
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    CANCELADO = "cancelado"

class TamanhoEnum(str, Enum):
    PEQUENA = "pequena"
    MEDIA = "média"
    GRANDE = "grande"

class BaseResponse(BaseModel):
    class Config:
        from_attributes = True

class UsuarioCreate(BaseModel):
    nome: str
    email: str
    senha: str

class LoginUsuario(BaseModel):
    email: str
    senha: str

class UsuarioResponse(BaseResponse):
    id: int
    nome: str
    email: str
    ativo: bool
    admin: bool
    

class PedidoCreate(BaseModel):
    item: list[ItemCreate]

class PedidoResponse(BaseResponse):
    id: int
    status: StatusEnum
    usuario_id: int
    preco: Decimal
    item: list[ItemResponse] = []

class ItemCreate(BaseModel):
    quantidade: int
    sabor: str
    tamanho: TamanhoEnum
    preco_unidade: Decimal

class ItemResponse(BaseResponse):
    id: int
    quantidade: int
    sabor: str
    tamanho: TamanhoEnum
    preco_unidade: Decimal
    pedido_id: int
