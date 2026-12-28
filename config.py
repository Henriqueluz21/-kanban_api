import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()

class Config:
    """Configurações da aplicação"""

    # Configurações do Banco de Dados
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_USERNAME = os.getenv("DB_USERNAME", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
    DB_NAME = os.getenv("DB_NAME", "kanban_db")

    # Configurações da Aplicação
    APP_NAME = os.getenv("APP_NAME", "plataforma-kanban")
    APP_DEBUG = os.getenv("APP_DEBUG", "True").lower() == "true"
    SECRET_KEY = os.getenv("SECRET_KEY", "sua_chave_secreta_padrao")

    # Configurações de Vencimento
    DIAS_LIMITE_ATRASADO = int(os.getenv("DIAS_LIMITE_ATRASADO", "3"))

    @staticmethod
    def validar_config():
        """Validar se as configurações essenciais estão presentes"""
        required = ["DB_HOST", "DB_PORT", "DB_USERNAME", "DB_PASSWORD", "DB_NAME"]
        missing = [var for var in required if not getattr(Config, var, None)]
        if missing:
            raise ValueError(f"Variáveis de ambiente obrigatórias ausentes: {missing}")
        return True