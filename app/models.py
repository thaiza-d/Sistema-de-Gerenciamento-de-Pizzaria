from app.database import Base
from sqlalchemy import Column, String, BigInteger, Boolean, ForeignKey, DECIMAL, Enum, Integer
import enum
from sqlalchemy.orm import relationship

class Status(enum.Enum):
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    CANCELADO = "cancelado"

class Tamanho(enum.Enum):
     PEQUENA = "pequena"
     MEDIA = "média"
     GRANDE = "grande"

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(BigInteger, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    senha = Column(String(225), nullable=False)
    ativo = Column(Boolean, default = False)
    admin = Column(Boolean, default=False)

    pedido = relationship("Pedido", back_populates="usuario")

class Pedido(Base):
    __tablename__ = "pedidos"
    id = Column(BigInteger, primary_key=True, index=True)
    status = Column(Enum(Status), default= Status.PENDENTE)
    usuario_id = Column(ForeignKey("usuarios.id"))
    preco = Column(DECIMAL(10,2), default= 0)

    usuario = relationship("Usuario", back_populates="pedido")
    item = relationship("ItemPedido", back_populates="pedido", cascade="all, delete")


class ItemPedido(Base):
     __tablename__ = "itens_pedido"
     id = Column(BigInteger, primary_key=True, index=True)
     quantidade = Column(Integer, nullable=False)
     sabor = Column(String(50),nullable=False)
     tamanho = Column(Enum(Tamanho),nullable=False)
     preco_unidade = Column(DECIMAL(10,2), nullable=False)
     pedido_id = Column(ForeignKey("pedidos.id"))

     pedido = relationship("Pedido", back_populates="item")
