from pydantic import BaseModel, Field, validator
from datetime import datetime
from models.atividade import Atividade, CategoriaAtividade

class AtividadeSchema(BaseModel):
    """Schema para validação e serialização de atividades"""
    id: str = Field(default_factory=lambda str: str(id))
    descricao: str = Field(..., min_length=1, max_length=500)
    data_vencimento: datetime = Field(None)
    concluida: bool = Field(default=False)
    categoria: CategoriaAtividade = Field(default=CategoriaAtividade.EM_PROCESSO)
    data_criacao: datetime = Field(default_factory=datetime.now)

    @validator('data_vencimento')
    def validar_data_vencimento(cls, value):
        """Valida regras de negócio para data de vencimento"""
        if value:
            # Verificar se data não é menor que data atual
            if value < datetime.now():
                raise ValueError("Data de vencimento não pode ser menor que a data atual")
        return value

    @validator('categoria')
    def validar_categoria(cls, value):
        """Valida que categoria é um valor válido"""
        if isinstance(value, str):
            try:
                value = CategoriaAtividade(value)
            except ValueError:
                raise ValueError(f"Categoria inválida. Use: {[c.value for c in CategoriaAtividade]}")
        return value

    class Config:
        """Configurações do Pydantic"""
        allow_population_by_field_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    def to_dict(self):
        """Converte para dicionário"""
        return self.dict()

    @classmethod
    def from_atividade(cls, atividade: Atividade):
        """Cria schema a partir de modelo de atividade"""
        return cls(
            id=str(atividade.id),
            descricao=atividade.descricao,
            data_vencimento=atividade.data_vencimento,
            concluida=atividade.concluida,
            categoria=atividade.categoria,
            data_criacao=atividade.data_criacao
        )