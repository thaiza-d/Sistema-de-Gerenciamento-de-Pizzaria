from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from ..schemas import PedidoCreate, StatusEnum, PedidoResponse, ItemCreate, ItemResponse
from ..models import Pedido, Usuario, ItemPedido
from ..main import pwd_context
from ..dependencies import get_db, verificar_token

order_router = APIRouter(prefix="/order", tags=["order"], dependencies=[Depends(verificar_token)])


@order_router.post("/criar-pedido")
async def criar_pedido(pedido: PedidoCreate, db: Session=Depends(get_db), usuario: Usuario=Depends(verificar_token)):
    novo_pedido = Pedido(
        usuario_id = usuario.id
    )
    db.add(novo_pedido)
    db.flush()
    preco_total = 0
    for item in pedido.item:
        novo_item= ItemPedido (
            quantidade = item.quantidade,
            sabor= item.sabor,
            tamanho= item.tamanho,
            preco_unidade= item.preco_unidade,
            pedido_id = novo_pedido.id
        )
        preco_total +=item.preco_unidade * item.quantidade
        db.add(novo_item)
        # somar todos os precos de todos os itens dos pedidos
        # editar o campor "preco" o valor final do pedido
    novo_pedido.preco = preco_total
    db.flush()
    db.commit()
    db.refresh(novo_pedido)
    return {
        "mensagem": f"Pedido criado com sucesso! ID:{novo_pedido}",
        "preco_total": novo_pedido.preco
        }

@order_router.put("/pedido/cancelar/{id}")
async def cancelar_pedido(id: int, pedido_completo: PedidoResponse, usuario: Usuario = Depends(verificar_token), db: Session = Depends(get_db)):
    #verifica se o id existe
    pedido = db.query(Pedido).filter(Pedido.id == id).first()
    if not pedido:
        raise HTTPException(status_code= 404, detail="Pedido não encontrado!")
    #verifica se o pedido já foi cancelado anteriormente
    if pedido.status == StatusEnum.CANCELADO:
        raise HTTPException(status_code=400, detail="Esse pedido já está cancelado")
    # verifica se quem ta cancelando é admin ou o próprio usuário do pedido
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(status_code= 403, detail="Não autorizado")
    #cancela o pedido
    pedido.status = StatusEnum.CANCELADO
    #salva
    db.commit()
    db.refresh(pedido)
    return {
        "message": f"O pedido {id} foi cancelado com sucesso!",
        "pedido":  pedido_completo
        }

@order_router.get("/listar-todos")
async def listar_pedidos(db: Session = Depends(get_db), usuario: Usuario=Depends(verificar_token)):
    if not usuario.admin:
        raise HTTPException(status_code=403, detail="Você não tem autorização para fazer essa operação")
    else:
        pedidos = db.query(Pedido).filter(PedidoResponse).all()
        return{
            "pedidos": pedidos
        }
    
@order_router.get("/listar-usuario", response_model=list[PedidoResponse])
async def listar_pedidos_usuario(db: Session=Depends(get_db), usuario: Usuario=Depends(verificar_token)):
    pedidos = db.query(Pedido).filter(Pedido.usuario_id==usuario.id).all()
    if not pedidos:
        raise HTTPException(status_code=404, detail="Usuário não possui pedidos")
    return pedidos

@order_router.delete("/pedido/remover/{id_pedido}")
async def remover_item(id_pedido: int, db: Session=Depends(get_db), usuario:Usuario=Depends(verificar_token)):
    item_pedido = db.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not item_pedido:
        raise HTTPException(status_code=404, detail="Item não encontrado ou inexistente")
    if not usuario.admin and usuario.id != item_pedido.usuario_id:
        raise HTTPException(status_code=403, detail="Usuário não possui autorização")
    db.delete(item_pedido)
    db.commit()
    return {"mensagem": f"Pedido ID:{item_pedido.id} removido com sucesso!"}