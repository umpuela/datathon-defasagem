from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StudentData(BaseModel):
    ra: str | None = "000"

    ano_ref: int = Field(..., description="Ano letivo atual")
    genero: Literal["Masculino", "Feminino"] = Field(
        ..., description="Sexo biológico do estudante"
    )
    instituicao_de_ensino: Literal[
        "Pública", "Privada", "Concluído", "Não Informado"
    ] = Field(..., description="Tipo da instituição de ensino do estudante")
    qtd_anos_vinculo: int = Field(
        ..., ge=0, description="Quantidade de anos que o aluno faz parte da associação"
    )
    fase: int = Field(
        ..., ge=0, le=9, description="Fase atual do estudante na associação"
    )
    pedra_atual: Literal["Quartzo", "Ágata", "Amestista", "Topázio"] = Field(
        ..., description="Classificação da pedra atual baseada no INDE"
    )

    ian: float = Field(
        ..., ge=0.0, le=10.0, description="Indicador de adequação de nível"
    )
    ida: float = Field(
        ..., ge=0.0, le=10.0, description="Indicador de desempenho acadêmico"
    )
    ieg: float = Field(..., ge=0.0, le=10.0, description="Indicador de engajamento")
    iaa: float = Field(..., ge=0.0, le=10.0, description="Indicador de autoavaliação")
    ips: float = Field(..., ge=0.0, le=10.0, description="Indicador psicossocial")
    ipp: float = Field(..., ge=0.0, le=10.0, description="Indicador psicopedagógico")
    ipv: float = Field(..., ge=0.0, le=10.0, description="Indicador de ponto de virada")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "ano_ref": 2023,
                "genero": "Masculino",
                "instituicao_de_ensino": "Pública",
                "qtd_anos_vinculo": 3,
                "fase": 5,
                "pedra_atual": "Ágata",
                "ian": 8.5,
                "ida": 9.2,
                "ieg": 7.8,
                "ips": 7.2,
                "iaa": 8.9,
                "ipp": 8.7,
                "ipv": 6.5,
            }
        },
    )
