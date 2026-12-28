from models.atividade import Atividade, CategoriaAtividade
from datetime import datetime

class AtividadeRepository:
    def __init__(self, db_connection=None):
        self.db = db_connection

    def salvar(self, atividade):
        """Salva uma atividade no banco de dados"""
        # Lógica para salvar no PostgreSQL
        pass

    def listar_todas(self):
        """Lista todas as atividades"""
        # Lógica para listar do PostgreSQL
        return []

    def listar_por_categoria(self, categoria):
        """Lista atividades por categoria"""
        # Lógica para listar do PostgreSQL por categoria
        return []

    def encontrar_por_id(self, id):
        """Encontra uma atividade pelo ID"""
        # Lógica para buscar do PostgreSQL
        return None

    def atualizar(self, atividade):
        """Atualiza uma atividade existente"""
        # Lógica para atualizar no PostgreSQL
        pass

    def remover(self, id):
        """Remove uma atividade"""
        # Lógica para remover do PostgreSQL
        pass

    def verificar_vencimentos(self):
        """Verifica todas as atividades e atualiza status de vencimento"""
        atividades = self.listar_todas()
        agora = datetime.now()

        for atividade in atividades:
            if atividade.concluida:
                continue

            if atividade.data_vencimento:
                if agora > atividade.data_vencimento:
                    atividade.categoria = CategoriaAtividade.ATRASADO
                    self.atualizar(atividade)