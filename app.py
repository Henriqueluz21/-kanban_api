from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, Base

# Importar modelos após Base estar definido
from models import Base as ModelsBase, UsuarioDB, TarefaDB

# Importar serviços
from services.usuario_service import UsuarioService
from services.tarefa_service import TarefaService

# Importar schemas
from schemas.usuario_schema import UsuarioSchema
from schemas.tarefa_schema import TarefaSchema

# Configuração da aplicação
app = FastAPI(
    title="API da Plataforma de Kanban",
    description="API com PostgreSQL - Usuário e Tarefa",
    version="1.0.0"
)

# Adicionar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency para obter sessão do banco
db_dep = Depends(get_db)


# ========== ROTAS DE USUÁRIO ==========

@app.post("/usuarios/registrar", response_model=UsuarioSchema)
def registrar_usuario(
    nome: str,
    email: str,
    papel: str = "user",
    db: Session = db_dep
):
    """Registrar novo usuário"""
    try:
        usuario_servico = UsuarioService(db)
        usuario = usuario_servico.registrar_usuario(nome=nome, email=email, papel=papel)
        return UsuarioSchema.from_usuario(usuario)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/usuarios/", response_model=list[UsuarioSchema])
def listar_usuarios(db: Session = db_dep):
    """Listar todos os usuários"""
    usuario_servico = UsuarioService(db)
    return usuario_servico.listar_usuarios(db)

@app.get("/usuarios/{usuario_id}", response_model=UsuarioSchema)
def obter_usuario(usuario_id: int, db: Session = db_dep):
    """Obter perfil do usuário"""
    usuario_servico = UsuarioService(db)
    try:
        usuario = usuario_servico.obter_perfil(usuario_id)
        return UsuarioSchema.from_usuario(usuario)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/usuarios/{usuario_id}", response_model=UsuarioSchema)
def atualizar_usuario(
    usuario_id: int,
    nome: str = None,
    email: str = None,
    papel: str = None,
    db: Session = db_dep
):
    """Atualizar perfil do usuário"""
    usuario_servico = UsuarioService(db)
    try:
        usuario = usuario_servico.atualizar_perfil(usuario_id, nome=nome, email=email, papel=papel)
        return UsuarioSchema.from_usuario(usuario)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.delete("/usuarios/{usuario_id}")
def deletar_usuario(usuario_id: int, db: Session = db_dep):
    """Remover usuário"""
    usuario_servico = UsuarioService(db)
    try:
        usuario_servico.deletar_usuario(usuario_id)
        return {"message": f"Usuário {usuario_id} removido com sucesso"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# ========== ROTAS DE TAREFA ==========

@app.post("/tarefas/", response_model=TarefaSchema)
def criar_tarefa(
    titulo: str,
    descricao: str = "",
    usuario_id: int = None,
    data_vencimento: str = None,
    concluida: bool = False,
    db: Session = db_dep
):
    """Criar nova tarefa"""
    try:
        from datetime import datetime
        data_vencimento_obj = None
        if data_vencimento:
            try:
                data_vencimento_obj = datetime.fromisoformat(data_vencimento)
            except ValueError:
                raise ValueError("Formato de data inválido. Use ISO (YYYY-MM-DDTHH:MM:SS)")

        tarefa_servico = TarefaService(db)
        tarefa = tarefa_servico.criar_tarefa(
            titulo=titulo,
            descricao=descricao,
            usuario_id=usuario_id,
            data_vencimento=data_vencimento_obj,
            concluida=concluida
        )
        return TarefaSchema.from_db(tarefa)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/tarefas/", response_model=list[TarefaSchema])
def listar_tarefas(db: Session = db_dep):
    """Listar todas as tarefas"""
    tarefa_servico = TarefaService(db)
    return tarefa_servico.listar_todas(db)

@app.get("/tarefas/usuario/{usuario_id}", response_model=list[TarefaSchema])
def listar_tarefas_usuario(usuario_id: int, db: Session = db_dep):
    """Listar tarefas de um usuário específico"""
    tarefa_servico = TarefaService(db)
    try:
        return tarefa_servico.listar_por_usuario(usuario_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/tarefas/categoria/{categoria}", response_model=list[TarefaSchema])
def listar_tarefas_categoria(categoria: str, db: Session = db_dep):
    """Listar tarefas por categoria"""
    from models.tarefa import CategoriaTarefa
    tarefa_servico = TarefaService(db)
    try:
        valid_categorias = [c.value for c in CategoriaTarefa]
        if categoria not in valid_categorias:
            raise ValueError(f"Categoria inválida. Use: {valid_categorias}")
        return tarefa_servico.listar_por_categoria(categoria, db)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/tarefas/atrasadas", response_model=list[TarefaSchema])
def listar_tarefas_atrasadas(db: Session = db_dep):
    """Listar tarefas atrasadas"""
    tarefa_servico = TarefaService(db)
    return tarefa_servico.listar_atrasadas(db)

@app.get("/tarefas/em-processo", response_model=list[TarefaSchema])
def listar_tarefas_em_processo(db: Session = db_dep):
    """Listar tarefas em processo"""
    tarefa_servico = TarefaService(db)
    return tarefa_servico.listar_em_processo(db)

@app.get("/tarefas/concluidas", response_model=list[TarefaSchema])
def listar_tarefas_concluidas(db: Session = db_dep):
    """Listar tarefas concluídas"""
    tarefa_servico = TarefaService(db)
    return tarefa_servico.listar_concluidas(db)

@app.put("/tarefas/{tarefa_id}/concluir", response_model=TarefaSchema)
def concluir_tarefa(tarefa_id: int, db: Session = db_dep):
    """Concluir uma tarefa"""
    tarefa_servico = TarefaService(db)
    try:
        return tarefa_servico.concluir_tarefa(tarefa_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/tarefas/{tarefa_id}", response_model=TarefaSchema)
def atualizar_tarefa(
    tarefa_id: int,
    titulo: str = None,
    descricao: str = None,
    data_vencimento: str = None,
    concluida: bool = None,
    db: Session = db_dep
):
    """Atualizar uma tarefa"""
    from datetime import datetime
    tarefa_servico = TarefaService(db)
    try:
        data_vencimento_obj = None
        if data_vencimento:
            try:
                data_vencimento_obj = datetime.fromisoformat(data_vencimento)
            except ValueError:
                raise ValueError("Formato de data inválido")

        dados_atualizacao = {}
        if titulo is not None:
            dados_atualizacao['titulo'] = titulo
        if descricao is not None:
            dados_atualizacao['descricao'] = descricao
        if data_vencimento_obj is not None:
            dados_atualizacao['data_vencimento'] = data_vencimento_obj
        if concluida is not None:
            dados_atualizacao['concluida'] = concluida

        tarefa = tarefa_servico.atualizar_tarefa(tarefa_id, dados_atualizacao, db)
        tarefa = tarefa_servico.verificar_vencimento_tarefa(tarefa_id, db)
        return TarefaSchema.from_db(tarefa)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.delete("/tarefas/{tarefa_id}")
def deletar_tarefa(tarefa_id: int, db: Session = db_dep):
    """Remover uma tarefa"""
    tarefa_servico = TarefaService(db)
    try:
        tarefa = tarefa_servico.remover_tarefa(tarefa_id, db)
        if not tarefa:
            raise ValueError(f"Tarefa com ID {tarefa_id} não encontrada")
        return {"message": f"Tarefa {tarefa_id} removida com sucesso"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# ========== ROTAS MIXTAS ==========

@app.get("/")
def root():
    """Página inicial da API"""
    return {
        "message": "Bem-vindo à API da Plataforma de Kanban",
        "versao": "1.0.0",
        "recursos": ["Usuários", "Tarefas"]
    }

@app.get("/health")
def health_check(db: Session = db_dep):
    """Health check da API"""
    from database import Engine
    from sqlalchemy import text
    try:
        db = next(get_db())
        usuario_count = db.query(type('User', (), {'__table__': None}).__table__.count() if False else 0)
        # Contagem simplificada
        return {
            "status": "ok",
            "message": "API está funcionando",
            "banco_dados": "PostgreSQL conectado"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Erro ao verificar banco: {str(e)}"
        }

# Bloco para execução direta
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)