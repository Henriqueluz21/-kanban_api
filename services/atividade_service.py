from repositories.atividade_repository import AtividadeRepository
from models.atividade import Atividade, CategoriaAtividade
from datetime import datetime

class AtividadeService:
    def __init__(self, repository=None):
        self.repository = repository or AtividadeRepository()

    def criar_atividade(self, descricao, data_vencimento=None, concluida=False):
        """Cria uma nova atividade com validação de regras de negócio"""
        # Validar que data de vencimento não pode ser menor que data atual
        if data_vencimento:
            if isinstance(data_vencimento, str):
                data_vencimento = datetime.fromisoformat(data_vencimento)

            if data_vencimento < datetime.now():
                raise ValueError("Data de vencimento não pode ser menor que a data atual")

        # Criar a atividade
        atividade = Atividade(
            id=None,  # Será gerado pelo banco
            descricao=descricao,
            data_vencimento=data_vencimento,
            concluida=concluida
        )

        # Salvar no repositório
        self.repository.salvar(atividade)

        # Verificar vencimento imediatamente
        self.repository.verificar_vencimentos()

        return atividade

    def concluir_atividade(self, id):
        """Conclui uma atividade e atualiza categoria"""
        atividade = self.repository.encontrar_por_id(id)
        if not atividade:
            raise ValueError(f"Atividade com ID {id} não encontrada")

        atividade.concluir()
        self.repository.atualizar(atividade)
        return atividade

    def listar_por_categoria(self, categoria):
        """Lista atividades por categoria"""
        valid_categorias = [c.value for c in CategoriaAtividade]
        if categoria not in valid_categorias:
            raise ValueError(f"Categoria inválida. Use: {valid_categorias}")

        return self.repository.listar_por_categoria(categoria)

    def listar_todas(self):
        """Lista todas as atividades"""
        return self.repository.listar_todas()

    def atualizar_categoria(self, id, nova_categoria):
        """Atualiza a categoria de uma atividade"""
        atividade = self.repository.encontrar_por_id(id)
        if not atividade:
            raise ValueError(f"Atividade com ID {id} não encontrada")

        # Mapear string para enum
        try:
            categoria_enum = CategoriaAtividade(nova_categoria)
        except ValueError:
            raise ValueError(f"Categoria inválida: {nova_categoria}")

        atividade.categoria = categoria_enum
        self.repository.atualizar(atividade)
        return atividade