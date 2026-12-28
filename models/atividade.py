from datetime import datetime, timedelta
from enum import Enum

class CategoriaAtividade(Enum):
    CONCLUIDO = "concluido"
    ATRASADO = "atrasado"
    EM_PROCESSO = "em_processo"

class Atividade:
    def __init__(self, id, descricao, data_vencimento=None, concluida=False):
        self.id = id
        self.descricao = descricao
        self.data_vencimento = data_vencimento
        self.concluida = concluida
        self.categoria = self._determinar_categoria()
        self.data_criacao = datetime.now()

    def _determinar_categoria(self):
        # Regras de negócio para determinar a categoria
        if self.concluida:
            return CategoriaAtividade.CONCLUIDO

        if self.data_vencimento:
            hoje = datetime.now()
            # Se a data de vencimento for no passado e não concluída, está atrasada
            if self.data_vencimento < hoje:
                return CategoriaAtividade.ATRASADO
            # Se a data de vencimento for hoje
            elif self.data_vencimento == hoje:
                return CategoriaAtividade.ATRASADO
            # Se a data de vencimento for no futuro
            else:
                return CategoriaAtividade.EM_PROCESSO

        # Sem data de vencimento, está em processo
        return CategoriaAtividade.EM_PROCESSO

    def concluir(self):
        """Marca a atividade como concluída"""
        self.concluida = True
        self.categoria = CategoriaAtividade.CONCLUIDO

    def verificar_vencimento(self):
        """Verifica se a atividade chegou na data e atualiza categoria se necessário"""
        if not self.data_vencimento:
            return

        if self.concluida:
            return

        hoje = datetime.now()

        # Se passou da data de vencimento e não foi concluída
        if hoje > self.data_vencimento:
            self.categoria = CategoriaAtividade.ATRASADO

    def to_dict(self):
        """Converte a atividade para dicionário"""
        return {
            "id": self.id,
            "descricao": self.descricao,
            "data_vencimento": self.data_vencimento.isoformat() if self.data_vencimento else None,
            "concluida": self.concluida,
            "categoria": self.categoria.value,
            "data_criacao": self.data_criacao.isoformat()
        }

    @classmethod
    def from_dict(cls, data):
        """Cria uma atividade a partir de dicionário"""
        data_vencimento = None
        if data.get("data_vencimento"):
            data_vencimento = datetime.fromisoformat(data["data_vencimento"])

        return cls(
            id=data["id"],
            descricao=data["descricao"],
            data_vencimento=data_vencimento,
            concluida=data.get("concluida", False)
        )