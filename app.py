from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from schemas.atividade_schema import AtividadeSchema, CategoriaAtividade
from services.atividade_service import AtividadeService
from config import Config

# Validar configurações
Config.validar_config()

# Inicializar serviço
servico = AtividadeService()

# Criar aplicação FastAPI
app = FastAPI(
    title=Config.APP_NAME,
    description="API da Plataforma de Kanban",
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

# Rotas de Atividades

@app.post("/atividades/", response_model=AtividadeSchema)
def criar_atividade(atividade: AtividadeSchema):
    """Criar nova atividade"""
    try:
        nova_atividade = servico.criar_atividade(
            descricao=atividade.descricao,
            data_vencimento=str(atividade.data_vencimento) if atividade.data_vencimento else None,
            concluida=atividade.concluida
        )
        return nova_atividade
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/atividades/", response_model=list[AtividadeSchema])
def listar_atividades():
    """Listar todas as atividades"""
    return servico.listar_todas()

@app.get("/atividades/categoria/{categoria}", response_model=list[AtividadeSchema])
def listar_por_categoria(categoria: str):
    """Listar atividades por categoria"""
    try:
        return servico.listar_por_categoria(categoria)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/atividades/atrasadas", response_model=list[AtividadeSchema])
def listar_atrasadas():
    """Listar atividades atrasadas"""
    return servico.listar_por_categoria(CategoriaAtividade.ATRASADO.value)

@app.get("/atividades/em-processo", response_model=list[AtividadeSchema])
def listar_em_processo():
    """Listar atividades em processo"""
    return servico.listar_por_categoria(CategoriaAtividade.EM_PROCESSO.value)

@app.get("/atividades/concluidas", response_model=list[AtividadeSchema])
def listar_concluidas():
    """Listar atividades concluídas"""
    return servico.listar_por_categoria(CategoriaAtividade.CONCLUIDO.value)

@app.put("/atividades/{id}/concluir", response_model=AtividadeSchema)
def concluir_atividade(id: str):
    """Concluir uma atividade"""
    try:
        return servico.concluir_atividade(id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/atividades/{id}", response_model=AtividadeSchema)
def atualizar_atividade(id: str, atividade: AtividadeSchema):
    """Atualizar atividade"""
    try:
        # Atualizar categoria se fornecida
        if atividade.categoria:
            servico.atualizar_categoria(id, atividade.categoria.value)
        return servico.encontrar_por_id(id)  # Simplified for demo
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# Informações da API
@app.get("/")
def root():
    return {"message": "Bem-vindo à API da Plataforma de Kanban"}

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "API está funcionando"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)