import os, re, io, random
from datetime import date, datetime, timedelta, timezone
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, Depends, HTTPException, Request, Query
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt
from pwdlib import PasswordHash
from pydantic import BaseModel
from sqlalchemy import create_engine, String, Integer, DateTime, Text, Boolean, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session
import openpyxl
SECRET = os.getenv("SECRET_KEY", "TONGAS_BBQ_2026_TROCAR")
DBURL = (os.getenv("DATABASE_URL") or "sqlite:///./tongas.db").strip()
if DBURL.startswith("postgres://"): DBURL = DBURL.replace("postgres://", "postgresql://", 1)
if "render" in DBURL.lower() or "onrender" in DBURL.lower() or DBURL.startswith("postgresql"): DBURL = "sqlite:///./tongas.db"
engine = create_engine(DBURL, connect_args={"check_same_thread": False} if DBURL.startswith("sqlite") else {}, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
pwd = PasswordHash.recommended()
def agora(): return datetime.now(timezone.utc)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(primary_key=True)
    nome:Mapped[str]=mapped_column(String(120)); telefone:Mapped[str]=mapped_column(String(30), unique=True, index=True)
    email:Mapped[str]=mapped_column(String(180), default=""); foto:Mapped[str]=mapped_column(Text, default="")
    bairro:Mapped[str]=mapped_column(String(80), default="Matola"); tipo:Mapped[str]=mapped_column(String(30), default="Cliente")
    password_hash:Mapped[str]=mapped_column(String(255)); is_admin:Mapped[bool]=mapped_column(Boolean, default=False)
    is_active:Mapped[bool]=mapped_column(Boolean, default=True); tema:Mapped[str]=mapped_column(String(20), default="preto")
    created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Product(Base):
    __tablename__="products"
    id:Mapped[int]=mapped_column(primary_key=True)
    nome:Mapped[str]=mapped_column(String(120)); categoria:Mapped[str]=mapped_column(String(60), default="Comida")
    preco:Mapped[float]=mapped_column(Float, default=0); custo:Mapped[float]=mapped_column(Float, default=0)
    stock:Mapped[int]=mapped_column(Integer, default=0); stock_minimo:Mapped[int]=mapped_column(Integer, default=5)
    foto:Mapped[str]=mapped_column(Text, default=""); disponivel:Mapped[bool]=mapped_column(Boolean, default=True)
    updated_by:Mapped[str]=mapped_column(String(120), default=""); updated_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Venda(Base):
    __tablename__="vendas"
    id:Mapped[int]=mapped_column(primary_key=True)
    cliente:Mapped[str]=mapped_column(String(120), default="Cliente Balcao"); cliente_tel:Mapped[str]=mapped_column(String(30), default="")
    vendedor:Mapped[str]=mapped_column(String(120), default=""); produto:Mapped[str]=mapped_column(String(120))
    qtd:Mapped[int]=mapped_column(Integer, default=1); preco_unit:Mapped[float]=mapped_column(Float, default=0)
    total:Mapped[float]=mapped_column(Float, default=0); valor_pago:Mapped[float]=mapped_column(Float, default=0)
    troco:Mapped[float]=mapped_column(Float, default=0); custo_total:Mapped[float]=mapped_column(Float, default=0)
    lucro:Mapped[float]=mapped_column(Float, default=0); pagamento:Mapped[str]=mapped_column(String(40), default="Dinheiro")
    codigo_aut:Mapped[str]=mapped_column(String(20), default=""); codigo_entidade:Mapped[str]=mapped_column(String(20), default="")
    nome_entidade:Mapped[str]=mapped_column(String(30), default=""); estado:Mapped[str]=mapped_column(String(30), default="Pago")
    created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Pedido(Base):
    __tablename__="pedidos"
    id:Mapped[int]=mapped_column(primary_key=True)
    cliente:Mapped[str]=mapped_column(String(120)); telefone:Mapped[str]=mapped_column(String(30), default="")
    itens:Mapped[str]=mapped_column(Text, default=""); total:Mapped[float]=mapped_column(Float, default=0)
    pagamento:Mapped[str]=mapped_column(String(40), default="Dinheiro"); estado:Mapped[str]=mapped_column(String(30), default="Confirmado")
    localizacao:Mapped[str]=mapped_column(String(250), default="")
    mapa_link:Mapped[str]=mapped_column(Text, default="")
    venda_id:Mapped[int]=mapped_column(Integer, default=0)
    created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Despesa(Base):
    __tablename__="despesas"
    id:Mapped[int]=mapped_column(primary_key=True)
    descricao:Mapped[str]=mapped_column(String(180)); valor:Mapped[float]=mapped_column(Float, default=0)
    categoria:Mapped[str]=mapped_column(String(60), default="Geral"); criado_por:Mapped[str]=mapped_column(String(120), default="")
    created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Fecho(Base):
    __tablename__="fechos"
    id:Mapped[int]=mapped_column(primary_key=True)
    data:Mapped[str]=mapped_column(String(20)); vendas_total:Mapped[float]=mapped_column(Float, default=0)
    n_pedidos:Mapped[int]=mapped_column(Integer, default=0); despesas_total:Mapped[float]=mapped_column(Float, default=0)
    resultado:Mapped[float]=mapped_column(Float, default=0); confirmado_por:Mapped[str]=mapped_column(String(120), default="")
    created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Log(Base):
    __tablename__="logs"
    id:Mapped[int]=mapped_column(primary_key=True)
    quem:Mapped[str]=mapped_column(String(120), default=""); tipo:Mapped[str]=mapped_column(String(30), default="")
    acao:Mapped[str]=mapped_column(String(80)); detalhe:Mapped[str]=mapped_column(Text, default="")
    created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Fornecedor(Base):
    __tablename__="fornecedores"
    id:Mapped[int]=mapped_column(primary_key=True)
    nome:Mapped[str]=mapped_column(String(120)); telefone:Mapped[str]=mapped_column(String(30), default="")
    produto:Mapped[str]=mapped_column(String(120), default=""); preco_compra:Mapped[float]=mapped_column(Float, default=0)
    created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
class Compra(Base):
    __tablename__="compras"
    id:Mapped[int]=mapped_column(primary_key=True)
    fornecedor:Mapped[str]=mapped_column(String(120), default=""); produto:Mapped[str]=mapped_column(String(120), default="")
    qtd:Mapped[int]=mapped_column(Integer, default=0); valor_total:Mapped[float]=mapped_column(Float, default=0)
    criado_por:Mapped[str]=mapped_column(String(120), default=""); created_at:Mapped[datetime]=mapped_column(DateTime, default=agora)
try: Base.metadata.create_all(engine)
except Exception as e: print(e)
def dbdep():
    d=SessionLocal()
    try: yield d
    finally: d.close()
def log_action(d,quem,tipo,acao,detalhe=""):
    try: d.add(Log(quem=quem,tipo=tipo,acao=acao,detalhe=detalhe[:600])); d.commit()
    except Exception: d.rollback()
def make_token(u): return jwt.encode({"sub":str(u.id),"exp":datetime.now(timezone.utc)+timedelta(hours=24)},SECRET,algorithm="HS256")
def clean_tel(t): return re.sub(r"\D","",t or "")
def normalizar_tipo(t):
    t=(t or "Cliente").strip().lower()
    if "funcion" in t: return "Funcionário"
    if "admin" in t: return "Admin"
    return "Cliente"
def is_func(u): return u.is_admin or normalizar_tipo(u.tipo)=="Funcionário"
def boas_vindas(u): return f"Bem-vindo(a) à TONGA'S BBQ, {u.nome}! 🍔 GOOD IS NICE - Obrigado por estares connosco em Matola."
FOTOS = {"Água":"https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=600","Batatas Fritas":"https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=600","Batatas":"https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=600","Bolo":"https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600","Bolo de Chocolate":"https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600","Batido Pulso Runner":"https://images.unsplash.com/photo-1553787499-6f9133860278?w=600","Batido":"https://images.unsplash.com/photo-1553787499-6f9133860278?w=600","Sumo Cappy":"https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=600","Sumo":"https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=600","Sumo Natural":"https://images.unsplash.com/photo-1613478223719-2ab802602423?w=600","Hambúrguer":"https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600","Coca-Cola Lata":"https://images.unsplash.com/photo-1554866585-cd94860890b7?w=600","Coca":"https://images.unsplash.com/photo-1554866585-cd94860890b7?w=600","Prego":"https://images.unsplash.com/photo-1521390188846-e2a3a97453a0?w=600","Sanduíche / Sando":"https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=600","Sando":"https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=600","Frango":"https://images.unsplash.com/photo-1569058242253-92a9c755a0ec?w=600","Frango Assado":"https://images.unsplash.com/photo-1598103442097-8b74394b95c6?w=600","Pizza":"https://images.unsplash.com/photo-1513104890138-7c749659a591?w=600","Cachorro":"https://images.unsplash.com/photo-1612392062631-94dd858cba88?w=600","Churrasco":"https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=600","Arroz":"https://images.unsplash.com/photo-1516684732162-798a0062be99?w=600","Peixe":"https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?w=600"}
def foto_auto(nome, foto=""):
    if foto and foto.strip(): return foto.strip()
    n=(nome or "").lower().strip()
    for k,v in sorted(FOTOS.items(), key=lambda x:-len(x[0])):
        if k.lower() in n: return v
    return "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600"
def init_data():
    d=SessionLocal()
    try:
        tel=os.getenv("ADMIN_TELEFONE","840000000"); senha_admin=os.getenv("ADMIN_PASSWORD","TongasAdmin2026")
        adm=d.query(User).filter_by(telefone=tel).first()
        if not adm:
            d.add(User(nome="Tongas Admin",telefone=tel,tipo="Admin",password_hash=pwd.hash(senha_admin),is_admin=True)); d.commit()
        else:
            adm.is_admin=True; adm.is_active=True; d.commit()
        if d.query(Product).count()==0:
            dados=[("Água","Bebidas",50,25,100),("Batatas Fritas","Comida",180,80,40),("Bolo","Comida",300,150,15),("Batido Pulso Runner","Bebidas",250,120,20),("Sumo Cappy","Bebidas",150,70,30),("Hambúrguer","Comida",350,180,25),("Coca-Cola Lata","Bebidas",120,60,40),("Sumo Natural","Bebidas",200,90,20),("Prego","Comida",300,150,20),("Sanduíche / Sando","Comida",250,120,20),("Frango","Comida",400,200,20),("Sumo","Bebidas",150,70,25)]
            for n,c,p,cu,s in dados: d.add(Product(nome=n,categoria=c,preco=p,custo=cu,stock=s,foto=foto_auto(n)))
            d.commit()
        for p in d.query(Product).all():
            if not p.foto or p.foto.startswith("/static/img/"): p.foto=foto_auto(p.nome)
        d.commit()
    except Exception as e: print(e); d.rollback()
    finally: d.close()
try: init_data()
except Exception as e: print(e)
oauth=OAuth2PasswordBearer(tokenUrl="/api/login", auto_error=False)
def current_user(request:Request, tok:str=Depends(oauth), d:Session=Depends(dbdep)):
    token=tok or request.query_params.get("token")
    if not token:
        a=request.headers.get("Authorization","")
        if a.startswith("Bearer "): token=a.replace("Bearer ","")
    if not token: raise HTTPException(401,"Sessão inválida. Faz login.")
    try: uid=int(jwt.decode(token,SECRET,algorithms=["HS256"])["sub"])
    except Exception: raise HTTPException(401,"Sessão inválida.")
    u=d.get(User,uid)
    if not u or not u.is_active: raise HTTPException(401,"Conta indisponível.")
    return u
def admin_only(u:User=Depends(current_user)):
    if not u.is_admin: raise HTTPException(403,"Só Admin.")
    return u
def func_only(u:User=Depends(current_user)):
    if not is_func(u): raise HTTPException(403,"Só Funcionário / Admin.")
    return u
app=FastAPI(title="TONGAS BBQ")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
if os.path.isdir("static"): app.mount("/static", StaticFiles(directory="static"), name="static")
@app.get("/", response_class=HTMLResponse)
def home():
    if os.path.exists("static/index.html"): return open("static/index.html", encoding="utf-8").read()
    return "<h1>TONGA'S BBQ</h1>"
@app.get("/api/health")
def health(): return {"status":"ok","app":"TONGAS BBQ"}
class Register(BaseModel):
    nome:str; telefone:str; email:str=""; bairro:str="Matola"; tipo:str="Cliente"; password:str
class Login(BaseModel):
    telefone:str; password:str
class ProdIn(BaseModel):
    nome:str; categoria:str="Comida"; preco:float=0; custo:float=0; stock:int=0; stock_minimo:int=5; foto:str=""; disponivel:bool=True
class PrecoIn(BaseModel):
    preco:float
class StockIn(BaseModel):
    qtd:int
class VendaIn(BaseModel):
    produto_id:int; qtd:int=1; cliente:str="Cliente Balcão"; cliente_tel:str=""; pagamento:str="Dinheiro"; valor_pago:float=0
class PedidoIn(BaseModel):
    itens:list; pagamento:str="Dinheiro"; localizacao:str=""; mapa_link:str=""
class DespesaIn(BaseModel):
    descricao:str; valor:float; categoria:str="Geral"
class SenhaIn(BaseModel):
    antiga:str; nova:str
class PerfilIn(BaseModel):
    nome:str=""; bairro:str=""; email:str=""; foto:str=""
class FornIn(BaseModel):
    nome:str; telefone:str=""; produto:str=""; preco_compra:float=0
class CompraIn(BaseModel):
    fornecedor:str; produto:str; qtd:int=1; valor_total:float=0
class CriarFuncionarioIn(BaseModel):
    nome:str; telefone:str; email:str=""; bairro:str="Matola"; password:str
@app.post("/api/register")
def register(x:Register, d:Session=Depends(dbdep)):
    tel=clean_tel(x.telefone)
    if len(tel)<9: raise HTTPException(400,"Telefone inválido.")
    ex=d.query(User).filter_by(telefone=tel).first()
    if ex: raise HTTPException(409,"Já tens conta! Vai para Entrar e mete número + senha.")
    if len(x.password)<4: raise HTTPException(400,"Senha curta, usa 4+ caracteres.")
    if not x.nome.strip(): raise HTTPException(400,"Mete teu nome para te cadastrares.")
    if not x.bairro.strip(): raise HTTPException(400,"Mete tua localização / bairro para entrega.")
    # SEGURANÇA: Registo público SEMPRE cria Cliente. Ninguém pode criar Funcionário/Admin sozinho.
    tipo="Cliente"
    u=User(nome=x.nome.strip(),telefone=tel,email=x.email,bairro=x.bairro,tipo=tipo,password_hash=pwd.hash(x.password),is_admin=False)
    d.add(u); d.commit(); log_action(d,u.nome,tipo,"registo",f"{u.nome} - {tel} criou conta {tipo} - Local: {x.bairro} - Email: {x.email}")
    return {"token":make_token(u),"user":{"nome":u.nome,"tipo":u.tipo},"boas_vindas":boas_vindas(u)}
@app.post("/api/login")
def login(x:Login, d:Session=Depends(dbdep)):
    tel=clean_tel(x.telefone); u=d.query(User).filter_by(telefone=tel).first()
    if not u: raise HTTPException(401,"Este número ainda não tem conta. Clica em Criar Conta.")
    try: ok=pwd.verify(x.password,u.password_hash)
    except Exception: ok=False
    if not ok: raise HTTPException(401,"Telefone ou senha errada.")
    if not u.is_active: raise HTTPException(403,"Conta bloqueada / Demitido. Fala com o Admin.")
    log_action(d,u.nome,u.tipo,"login","Entrou")
    return {"token":make_token(u),"user":{"nome":u.nome,"tipo":u.tipo,"is_admin":u.is_admin},"boas_vindas":boas_vindas(u)}
@app.get("/api/me")
def me(u:User=Depends(current_user)):
    return {"id":u.id,"nome":u.nome,"telefone":u.telefone,"email":u.email,"foto":u.foto,"bairro":u.bairro,"tipo":u.tipo,"is_admin":u.is_admin,"tema":u.tema,"boas_vindas":boas_vindas(u)}
@app.put("/api/me")
def upd_me(x:PerfilIn, u:User=Depends(current_user), d:Session=Depends(dbdep)):
    if x.nome: u.nome=x.nome
    if x.bairro: u.bairro=x.bairro
    if x.email: u.email=x.email
    if x.foto: u.foto=x.foto
    d.commit(); return {"ok":True,"msg":"Perfil atualizado! Foto trocada."}
@app.post("/api/me/senha")
def senha(x:SenhaIn, u:User=Depends(current_user), d:Session=Depends(dbdep)):
    try: ok=pwd.verify(x.antiga,u.password_hash)
    except Exception: ok=False
    if not ok: raise HTTPException(401,"Senha antiga errada.")
    if len(x.nova)<4: raise HTTPException(400,"Nova senha muito curta")
    u.password_hash=pwd.hash(x.nova); d.commit(); log_action(d,u.nome,u.tipo,"senha_trocada","Trocou senha"); return {"ok":True,"msg":"Senha trocada!"}
@app.post("/api/tema")
def tema(tema:str=Query("preto"), u:User=Depends(current_user), d:Session=Depends(dbdep)):
    u.tema="branco" if tema=="branco" else "preto"; d.commit(); return {"ok":True,"tema":u.tema}
@app.get("/api/products")
def products(u:User=Depends(current_user), d:Session=Depends(dbdep)):
    is_admin=u.is_admin
    return [{"id":p.id,"nome":p.nome,"categoria":p.categoria,"preco":p.preco,"custo":p.custo if is_admin else 0,"stock":p.stock if is_admin or is_func(u) else 999,"stock_minimo":p.stock_minimo if is_admin else 0,"foto":p.foto,"disponivel":p.disponivel,"alerta":p.stock<=p.stock_minimo} for p in d.query(Product).order_by(Product.nome).all()]
@app.post("/api/products")
def add_p(x:ProdIn, u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    data=x.model_dump(); data["foto"]=foto_auto(x.nome, x.foto)
    p=Product(**data); p.updated_by=u.nome; d.add(p); d.commit(); log_action(d,u.nome,"Admin","produto_criar",f"{x.nome} - Preço {x.preco} MT - Stock {x.stock} - Foto automática"); return {"ok":True,"msg":"Produto adicionado! Foto automática."}
@app.put("/api/products/{pid}")
def edit_p(pid:int, x:ProdIn, u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    p=d.get(Product,pid)
    if not p: raise HTTPException(404,"Não existe")
    for k,v in x.model_dump().items(): setattr(p,k,v)
    if not x.foto: p.foto=foto_auto(p.nome)
    p.updated_by=u.nome; p.updated_at=agora(); d.commit(); log_action(d,u.nome,"Admin","produto_editar",f"Editou {p.nome} - Preço {p.preco}"); return {"ok":True}
@app.post("/api/products/{pid}/preco")
def mudar_preco(pid:int, x:PrecoIn, u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    p=d.get(Product,pid)
    if not p: raise HTTPException(404,"Não existe")
    antigo=p.preco; p.preco=x.preco; d.commit(); log_action(d,u.nome,"Admin","preco_mudado",f"{p.nome}: {antigo} MT -> {x.preco} MT"); return {"ok":True,"msg":f"Preço de {p.nome} mudado para {x.preco} MT"}
@app.post("/api/products/{pid}/stock")
def mudar_stock(pid:int, x:StockIn, u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    p=d.get(Product,pid)
    if not p: raise HTTPException(404,"Não existe")
    p.stock+=x.qtd; d.commit(); log_action(d,u.nome,"Admin","stock",f"{p.nome}: Stock agora {p.stock} (adicionou {x.qtd})"); return {"ok":True,"stock":p.stock}
@app.delete("/api/products/{pid}")
def del_p(pid:int, a:User=Depends(admin_only), d:Session=Depends(dbdep)):
    p=d.get(Product,pid)
    if not p: raise HTTPException(404,"Não existe")
    d.delete(p); d.commit(); log_action(d,a.nome,"Admin","produto_apagar",p.nome); return {"ok":True}
@app.get("/api/pedidos/meus")
def meus_pedidos(u:User=Depends(current_user), d:Session=Depends(dbdep)):
    if is_func(u): raise HTTPException(403,"Admin / Funcionário não tem Meus Pedidos. Vê em Encomendas Clientes.")
    lista=d.query(Pedido).filter_by(telefone=u.telefone).order_by(Pedido.created_at.desc()).all()
    return [{"id":x.id,"cliente":x.cliente,"itens":x.itens,"total":x.total,"pagamento":x.pagamento,"estado":x.estado,"localizacao":x.localizacao,"mapa_link":x.mapa_link,"venda_id":x.venda_id,"data":x.created_at.strftime("%d/%m/%Y %H:%M")} for x in lista]
@app.get("/api/pedidos/todos")
def todos_pedidos(u:User=Depends(func_only), d:Session=Depends(dbdep)):
    lista=d.query(Pedido).order_by(Pedido.created_at.desc()).all()
    return [{"id":x.id,"cliente":x.cliente,"telefone":x.telefone,"itens":x.itens,"total":x.total,"pagamento":x.pagamento,"estado":x.estado,"localizacao":x.localizacao,"mapa_link":x.mapa_link,"venda_id":x.venda_id,"data":x.created_at.strftime("%d/%m/%Y %H:%M")} for x in lista]
@app.get("/api/notificacoes")
def notificacoes(u:User=Depends(func_only), d:Session=Depends(dbdep)):
    pendentes=d.query(Pedido).filter(Pedido.estado.like("%Pendente%")).order_by(Pedido.created_at.desc()).all()
    todos=d.query(Pedido).order_by(Pedido.created_at.desc()).limit(5).all()
    return {"pendentes":len(pendentes),"ultimos":[{"id":x.id,"cliente":x.cliente,"itens":x.itens,"total":x.total,"estado":x.estado,"data":x.created_at.strftime("%d/%m %H:%M")} for x in pendentes],"ultimo_id":todos[0].id if todos else 0}
@app.post("/api/pedidos")
def criar_pedido(x:PedidoIn, u:User=Depends(current_user), d:Session=Depends(dbdep)):
    if is_func(u): raise HTTPException(403,"Admin / Funcionário não pode fazer encomenda. Encomenda é só para Cliente.")
    if not u.nome or not u.telefone: raise HTTPException(400,"Tens de te Cadastrar com Nome + Número + Localização + Email para fazer encomenda.")
    total=0; itens_txt=[]; custo_total=0
    for it in x.itens:
        p=d.get(Product,it.get("produto_id"))
        if not p or not p.disponivel: raise HTTPException(400,"Produto indisponível")
        q=int(it.get("qtd",1))
        if p.stock<q: raise HTTPException(400,f"Stock insuficiente: {p.nome} só tem {p.stock}")
        p.stock-=q; total+=p.preco*q; custo_total+=p.custo*q; itens_txt.append(f"{p.nome} x{q} = {p.preco*q} MT")
    loc=x.localizacao or u.bairro
    if not loc: raise HTTPException(400,"Mete tua localização para entrega.")
    ped=Pedido(cliente=u.nome,telefone=u.telefone,itens=" | ".join(itens_txt),total=total,pagamento=x.pagamento,estado="Pendente - A aguardar confirmação",localizacao=loc,mapa_link=x.mapa_link)
    d.add(ped); d.commit()
    cod_aut=str(random.randint(100000,999999)) if "M-PESA" in x.pagamento.upper() or "E-MOLA" in x.pagamento.upper() else ""
    ent="MPESA" if "M-PESA" in x.pagamento.upper() else ("E-MOLA" if "E-MOLA" in x.pagamento.upper() else "")
    v=Venda(cliente=u.nome,cliente_tel=u.telefone,vendedor="Online",produto=ped.itens,qtd=sum(int(i.get("qtd",1)) for i in x.itens),preco_unit=total,total=total,valor_pago=total,troco=0,custo_total=custo_total,lucro=total-custo_total,pagamento=x.pagamento,codigo_aut=cod_aut,codigo_entidade=ent,nome_entidade=ent,estado="Pago")
    d.add(v); d.commit(); ped.venda_id=v.id; d.commit(); log_action(d,u.nome,u.tipo,"pedido",f"Pedido #{ped.id}: {ped.itens} = {total} MT - Local: {loc} - Mapa: {x.mapa_link}")
    return {"ok":True,"id":ped.id,"venda_id":v.id,"total":total,"msg":f"✅ Pedido #{ped.id} enviado! Aguarda confirmação do Admin. Local: {loc}. Obrigado {u.nome}!"}
@app.post("/api/pedidos/{pid}/confirmar")
def confirmar_pedido(pid:int, u:User=Depends(func_only), d:Session=Depends(dbdep)):
    p=d.get(Pedido,pid)
    if not p: raise HTTPException(404,"Não existe")
    p.estado="✅ Confirmado - A preparar!"; d.commit(); log_action(d,u.nome,u.tipo,"pedido_confirmado",f"Confirmou Pedido #{pid} de {p.cliente} = {p.total} MT - Local: {p.localizacao}"); return {"ok":True,"msg":f"Pedido #{pid} confirmado! Cliente {p.cliente} vai ver a confirmação."}
@app.post("/api/pedidos/{pid}/cancelar")
def cancelar_pedido(pid:int, u:User=Depends(current_user), d:Session=Depends(dbdep)):
    p=d.get(Pedido,pid)
    if not p: raise HTTPException(404,"Não existe")
    if not is_func(u) and p.telefone!=u.telefone: raise HTTPException(403,"Não é teu pedido")
    if "Entregue" in p.estado: raise HTTPException(400,"Já foi entregue, não dá cancelar")
    p.estado="❌ Cancelado"; d.commit(); log_action(d,u.nome,u.tipo,"pedido_cancelado",f"Cancelou Pedido #{pid} de {p.cliente}"); return {"ok":True,"msg":"Encomenda cancelada"}
@app.post("/api/vendas")
def venda(x:VendaIn, u:User=Depends(func_only), d:Session=Depends(dbdep)):
    p=d.get(Product,x.produto_id)
    if not p: raise HTTPException(404,"Produto não existe")
    if p.stock<x.qtd: raise HTTPException(400,f"Stock insuficiente! Só tem {p.stock}")
    p.stock-=x.qtd; total=p.preco*x.qtd; valor_pago=x.valor_pago if x.valor_pago>0 else total; troco=max(0,valor_pago-total)
    pag=x.pagamento.upper()
    if "M-PESA" in pag or "MPESA" in pag: cod_aut=str(random.randint(100000,999999)); cod_ent="MPESA"; nome_ent="MPESA"
    elif "E-MOLA" in pag or "EMOLA" in pag: cod_aut=str(random.randint(100000,999999)); cod_ent="EMOLA"; nome_ent="E-MOLA"
    elif "VISA" in pag or "CARTAO" in pag: cod_aut=str(random.randint(100000,999999)); cod_ent="VISA"; nome_ent="VISA"
    else: cod_aut=""; cod_ent=""; nome_ent=""
    v=Venda(cliente=x.cliente,cliente_tel=x.cliente_tel,vendedor=u.nome,produto=p.nome,qtd=x.qtd,preco_unit=p.preco,total=total,valor_pago=valor_pago,troco=troco,custo_total=p.custo*x.qtd,lucro=total-p.custo*x.qtd,pagamento=x.pagamento,codigo_aut=cod_aut,codigo_entidade=cod_ent,nome_entidade=nome_ent,estado="Dívida" if "Fiado" in x.pagamento else "Pago")
    d.add(v); d.commit(); log_action(d,u.nome,u.tipo,"venda",f"{p.nome} x{x.qtd} = {total} MT para {x.cliente}"); return {"ok":True,"total":total,"venda_id":v.id,"codigo_aut":cod_aut}
@app.post("/api/vendas/{vid}/pagar")
def pagar(vid:int, u:User=Depends(func_only), d:Session=Depends(dbdep)):
    v=d.get(Venda,vid)
    if not v: raise HTTPException(404,"Não existe")
    v.estado="Pago"; d.commit(); log_action(d,u.nome,u.tipo,"pagar_divida",f"Pagou dívida venda #{vid} = {v.total} MT"); return {"ok":True,"msg":"Dívida paga!"}
@app.post("/api/despesas")
def desp(x:DespesaIn, u:User=Depends(func_only), d:Session=Depends(dbdep)):
    ds=Despesa(**x.model_dump(),criado_por=u.nome); d.add(ds); d.commit(); log_action(d,u.nome,u.tipo,"despesa",f"{x.descricao} = {x.valor} MT"); return {"ok":True}
@app.get("/api/dashboard")
def dash(u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    vendas=d.query(Venda).all(); produtos=d.query(Product).all(); users=d.query(User).all(); despesas=d.query(Despesa).all(); hoje=date.today()
    def soma(dia):
        vs=[x for x in vendas if x.created_at.date()==dia]; ds=[x for x in despesas if x.created_at.date()==dia]
        return {"data":dia.isoformat(),"label":dia.strftime("%d/%m"),"vendas":sum(x.total for x in vs),"lucro":sum(x.lucro for x in vs)-sum(x.valor for x in ds),"n":len(vs)}
    ult7=[soma(hoje-timedelta(days=i)) for i in range(6,-1,-1)]
    cont={}
    for v in vendas:
        for parte in v.produto.split(" | "):
            nome_prod=parte.split(" x")[0].strip() if " x" in parte else v.produto
            if nome_prod.startswith("Pedido"): continue
            cont[nome_prod]=cont.get(nome_prod,0)+1
    mais=sorted(cont.items(), key=lambda x:x[1], reverse=True)[:20]
    por_pag={}
    for v in vendas: por_pag[v.pagamento]=por_pag.get(v.pagamento,0)+v.total
    return {"hoje":ult7[-1],"grafico":ult7,"mais_vendidos":[{"produto":k,"qtd":v} for k,v in mais],"por_pagamento":por_pag,"totais":{"clientes":len([x for x in users if x.tipo=="Cliente"]),"funcionarios":len([x for x in users if normalizar_tipo(x.tipo)=="Funcionário"]),"produtos":len(produtos),"indisponiveis":len([p for p in produtos if not p.disponivel or p.stock<=0]),"vendas_total":sum(v.total for v in vendas),"lucro_liquido":sum(v.total for v in vendas)-sum(x.valor for x in despesas),"dividas":sum(v.total for v in vendas if v.estado=="Dívida")},"recentes":[{"id":v.id,"cliente":v.cliente,"produto":v.produto,"qtd":v.qtd,"total":v.total,"pagamento":v.pagamento,"estado":v.estado,"data":v.created_at.strftime("%d/%m %H:%M")} for v in sorted(vendas, key=lambda x:x.created_at, reverse=True)[:20]],"alertas":[f"ACABOU: {p.nome}" if p.stock<=0 else f"ESTÁ A ACABAR: {p.nome} - só tem {p.stock}" for p in produtos if p.stock<=p.stock_minimo]}
@app.get("/api/historico")
def historico(u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    vendas=d.query(Venda).order_by(Venda.created_at.desc()).limit(200).all()
    pedidos=d.query(Pedido).order_by(Pedido.created_at.desc()).limit(200).all()
    compras=d.query(Compra).order_by(Compra.created_at.desc()).limit(200).all()
    logs=d.query(Log).order_by(Log.created_at.desc()).limit(300).all()
    return {"vendas":[{"id":v.id,"data":v.created_at.strftime("%d/%m/%Y %H:%M"),"cliente":v.cliente,"vendedor":v.vendedor,"produto":v.produto,"qtd":v.qtd,"total":v.total,"pagamento":v.pagamento,"estado":v.estado} for v in vendas],"pedidos":[{"id":p.id,"data":p.created_at.strftime("%d/%m/%Y %H:%M"),"cliente":p.cliente,"itens":p.itens,"total":p.total,"pagamento":p.pagamento,"estado":p.estado,"localizacao":p.localizacao,"mapa_link":p.mapa_link,"venda_id":p.venda_id} for p in pedidos],"compras":[{"id":c.id,"data":c.created_at.strftime("%d/%m/%Y %H:%M"),"fornecedor":c.fornecedor,"produto":c.produto,"qtd":c.qtd,"total":c.valor_total} for c in compras],"logs":[{"data":l.created_at.strftime("%d/%m/%Y %H:%M"),"quem":l.quem,"tipo":l.tipo,"acao":l.acao,"detalhe":l.detalhe} for l in logs]}
@app.post("/api/historico/limpar")
def limpar_hist(u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    d.query(Log).delete(); d.query(Venda).delete(); d.query(Pedido).delete(); d.query(Despesa).delete(); d.query(Compra).delete(); d.query(Fecho).delete(); d.commit(); log_action(d,u.nome,"Admin","limpar_historico","Admin limpou toda história do sistema"); return {"ok":True,"msg":"História limpa!"}
@app.get("/api/financeiro")
def fin(u:User=Depends(func_only), d:Session=Depends(dbdep)):
    vendas=d.query(Venda).order_by(Venda.created_at.desc()).limit(300).all(); despesas=d.query(Despesa).order_by(Despesa.created_at.desc()).limit(300).all()
    return {"vendas":[{"id":v.id,"cliente":v.cliente,"produto":v.produto,"qtd":v.qtd,"total":v.total,"lucro":v.lucro,"pagamento":v.pagamento,"estado":v.estado,"data":v.created_at.isoformat()} for v in vendas],"despesas":[{"id":x.id,"descricao":x.descricao,"valor":x.valor,"categoria":x.categoria,"criado_por":x.criado_por,"data":x.created_at.isoformat()} for x in despesas],"resumo":{"entradas":sum(v.total for v in vendas),"lucro":sum(v.lucro for v in vendas),"saidas":sum(x.valor for x in despesas),"dividas":sum(v.total for v in vendas if v.estado=="Dívida")}}
@app.post("/api/fecho-diario")
def fecho(u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    hoje=date.today(); vs=[x for x in d.query(Venda).all() if x.created_at.date()==hoje]; ds=[x for x in d.query(Despesa).all() if x.created_at.date()==hoje]
    tv=sum(x.total for x in vs); td=sum(x.valor for x in ds)
    f=Fecho(data=hoje.isoformat(),vendas_total=tv,n_pedidos=len(vs),despesas_total=td,resultado=tv-td,confirmado_por=u.nome); d.add(f); d.commit(); log_action(d,u.nome,"Admin","fecho",f"Fecho {hoje} = {tv-td} MT"); return {"ok":True,"data":hoje.strftime("%d/%m/%Y"),"vendas_total":tv,"n_pedidos":len(vs),"despesas_total":td,"resultado":tv-td}
@app.get("/api/recibo/venda/{vid}", response_class=HTMLResponse)
def recibo(vid:int, d:Session=Depends(dbdep), u:User=Depends(current_user)):
    v=d.get(Venda,vid)
    if not v: raise HTTPException(404,"Não existe")
    if not is_func(u):
        ped=d.query(Pedido).filter_by(venda_id=v.id).first()
        e_dono=(v.cliente_tel==u.telefone or v.cliente==u.nome or (ped and ped.telefone==u.telefone))
        if not e_dono: raise HTTPException(403,"Não podes ver recibo de outra pessoa.")
    num=f"{v.id:05d}"; data=v.created_at.strftime("%d/%m/%Y"); hora=v.created_at.strftime("%H:%M:%S")
    ped2=d.query(Pedido).filter_by(venda_id=v.id).first()
    local_txt=ped2.localizacao if ped2 else ""; mapa_txt=ped2.mapa_link if ped2 else ""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Recibo {num}</title><style>@page{{size:80mm auto;margin:0}} *{{margin:0;padding:0}} body{{width:80mm;font-family:'Courier New',monospace;color:#000;background:#fff;padding:8px}} .center{{text-align:center}} p{{font-size:16px;line-height:1.4}} .big{{font-size:18px;font-weight:bold}} hr{{border:none;border-top:1px dashed #000;margin:6px 0}} button{{display:block;width:100%;padding:12px;background:#000;color:#fff;border:0;margin:10px 0}} a{{color:#000}} .logo-recibo{{width:180px;max-width:100%;display:block;margin:0 auto 6px}} @media print{{button{{display:none}}}} </style></head><body><div class="center"><img class="logo-recibo" src="/static/img/logo.png"><p><b>TONGA'S BBQ - GOOD IS NICE</b><br>Matola<br>Data: {data} Hora: {hora}</p></div><hr><p class="big">Receipt: {num}</p><p>Cliente: {v.cliente} - {v.cliente_tel}</p><p>Produto: {v.produto}</p><p>Qtd: {v.qtd} - Preço: {v.preco_unit} MT</p><p>Pagamento: {v.pagamento}</p><p>Codigo Aut: {v.codigo_aut or '------'}</p><p>Local entrega: {local_txt}</p><p>{('<a href="'+mapa_txt+'">Ver localização no Google Maps</a>') if mapa_txt else ''}</p><p class="big">MONTANTE: {v.total} MT | Pago: {v.valor_pago} MT | Troco: {v.troco} MT</p><p class="big">APROVADA - COPIA DO CLIENTE</p><p style="text-align:center">Obrigado! GOOD IS NICE 🍔</p><button onclick="window.print()">Imprimir</button><button onclick="window.close()">Fechar</button></body></html>"""
@app.get("/api/recibo/pedido/{pid}", response_class=HTMLResponse)
def recibo_pedido(pid:int, d:Session=Depends(dbdep), u:User=Depends(current_user)):
    p=d.get(Pedido,pid)
    if not p: raise HTTPException(404,"Pedido não existe")
    if not is_func(u) and p.telefone!=u.telefone: raise HTTPException(403,"Não é teu pedido")
    if p.venda_id: return recibo(p.venda_id, d, u)
    raise HTTPException(404,"Este pedido ainda não tem recibo")
@app.get("/api/export/excel")
def excel(d:Session=Depends(dbdep), u:User=Depends(func_only)):
    wb=openpyxl.Workbook(); ws=wb.active; ws.title="Vendas"; ws.append(["Data","Cliente","Vendedor","Produto","Qtd","Total MT","Lucro MT","Pagamento","Estado"])
    for v in d.query(Venda).all(): ws.append([v.created_at.strftime("%d/%m/%Y %H:%M"),v.cliente,v.vendedor,v.produto,v.qtd,v.total,v.lucro,v.pagamento,v.estado])
    ws2=wb.create_sheet("Produtos"); ws2.append(["Produto","Categoria","Preco","Custo","Stock"])
    for p in d.query(Product).all(): ws2.append([p.nome,p.categoria,p.preco,p.custo,p.stock])
    ws3=wb.create_sheet("Compras"); ws3.append(["Data","Fornecedor","Produto","Qtd","Total"])
    for c in d.query(Compra).all(): ws3.append([c.created_at.strftime("%d/%m/%Y %H:%M"),c.fornecedor,c.produto,c.qtd,c.valor_total])
    buf=io.BytesIO(); wb.save(buf); buf.seek(0)
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition":"attachment; filename=tongas_bbq.xlsx"})
@app.get("/api/pessoas")
def pessoas(u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    return [{"id":x.id,"nome":x.nome,"telefone":x.telefone,"email":x.email,"bairro":x.bairro,"tipo":x.tipo,"active":x.is_active} for x in d.query(User).all()]
@app.post("/api/pessoas/criar")
def criar_funcionario(x:CriarFuncionarioIn, a:User=Depends(admin_only), d:Session=Depends(dbdep)):
    tel=clean_tel(x.telefone)
    if len(tel)<9: raise HTTPException(400,"Telefone inválido.")
    ex=d.query(User).filter_by(telefone=tel).first()
    if ex: raise HTTPException(409,"Este número já tem conta.")
    if len(x.password)<4: raise HTTPException(400,"Senha curta, usa 4+ caracteres.")
    u=User(nome=x.nome.strip(),telefone=tel,email=x.email,bairro=x.bairro,tipo="Funcionário",password_hash=pwd.hash(x.password),is_admin=False,is_active=True)
    d.add(u); d.commit(); log_action(d,a.nome,"Admin","funcionario_criado",f"Criou funcionário {u.nome} - {tel}")
    return {"ok":True,"msg":f"Funcionário {u.nome} criado! Ele entra com {tel} + senha que deste."}
@app.post("/api/pessoas/{pid}/demitir")
def demitir(pid:int, a:User=Depends(admin_only), d:Session=Depends(dbdep)):
    u=d.get(User,pid)
    if not u or u.is_admin: raise HTTPException(400,"Não podes demitir o Admin")
    u.is_active=False; d.commit(); log_action(d,a.nome,"Admin","demitir",f"Demitiu {u.nome} ({u.tipo}) - {u.telefone}"); return {"ok":True,"msg":f"{u.nome} demitido / bloqueado"}
@app.post("/api/pessoas/{pid}/reativar")
def reativar(pid:int, a:User=Depends(admin_only), d:Session=Depends(dbdep)):
    u=d.get(User,pid)
    if not u: raise HTTPException(404,"Não existe")
    u.is_active=True; d.commit(); log_action(d,a.nome,"Admin","reativar",f"Reativou {u.nome}"); return {"ok":True}
@app.delete("/api/pessoas/{pid}")
def apagar_pessoa(pid:int, a:User=Depends(admin_only), d:Session=Depends(dbdep)):
    u=d.get(User,pid)
    if not u or u.is_admin: raise HTTPException(400,"Não podes apagar o Admin")
    d.delete(u); d.commit(); return {"ok":True}
@app.get("/api/fornecedores")
def list_forn(u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    return [{"id":x.id,"nome":x.nome,"telefone":x.telefone,"produto":x.produto,"preco_compra":x.preco_compra} for x in d.query(Fornecedor).all()]
@app.post("/api/fornecedores")
def add_forn(x:FornIn, u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    f=Fornecedor(**x.model_dump()); d.add(f); d.commit(); log_action(d,u.nome,"Admin","fornecedor",f"Adicionou fornecedor {x.nome} - {x.produto}"); return {"ok":True}
@app.delete("/api/fornecedores/{fid}")
def del_forn(fid:int, a:User=Depends(admin_only), d:Session=Depends(dbdep)):
    f=d.get(Fornecedor,fid)
    if f: d.delete(f); d.commit()
    return {"ok":True}
@app.post("/api/compras")
def add_compra(x:CompraIn, u:User=Depends(admin_only), d:Session=Depends(dbdep)):
    c=Compra(**x.model_dump(),criado_por=u.nome); d.add(c)
    p=d.query(Product).filter_by(nome=x.produto).first()
    if p: p.stock+=x.qtd
    d.commit(); log_action(d,u.nome,"Admin","compra",f"Comprou {x.qtd}x {x.produto} de {x.fornecedor} = {x.valor_total} MT"); return {"ok":True,"msg":"Compra registada + Stock atualizado"}
@app.get("/api/logs")
def logs(a:User=Depends(admin_only), d:Session=Depends(dbdep)):
    return [{"data":l.created_at.strftime("%d/%m/%Y %H:%M"),"quem":l.quem,"tipo":l.tipo,"acao":l.acao,"detalhe":l.detalhe} for l in d.query(Log).order_by(Log.created_at.desc()).limit(300).all()]
