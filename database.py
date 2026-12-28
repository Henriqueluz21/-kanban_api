"""Módulo de conexão com PostgreSQL usando SQLAlchemy ORM"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()

# Obter configurações do banco de dados
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Construir URL de conexão usando psycopg2 (compatível com psycopg2-binary instalado)
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    # Usar URL fornecida diretamente, converter se necessário
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
    elif DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)
    # Se já for postgresql+psycopg2://, usa como está
elif all([DB_NAME, DB_USER, DB_PASSWORD]):
    # Montar URL a partir de componentes individuais - USAR psycopg2
    DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
else:
    raise ValueError(
        "Configure DATABASE_URL no .env ou certifique-se de que "
        "DB_NAME, DB_USER e DB_PASSWORD estão definidos no .env"
    )

# Criar engine - NÃO echo=True em produção para não poluir logs
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    # echo=False por padrão - set True apenas para debug
)

# Criar sessão local
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base para modelos ORM - NÃO criar tabelas aqui
# Tabelas devem ser criadas explicitamente via migrações (Alembic)
# ou chamando Base.metadata.create_all() apenas na inicialização controlada
Base = declarative_base()


# Função para obter sessão de banco de dados
def get_db():
    """
    Dependency que fornece uma sessão de banco de dados.
    A sessão é fechada automaticamente após o uso.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()