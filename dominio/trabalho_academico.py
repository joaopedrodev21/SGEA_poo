from enum import Enum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .participante import Avaliador, Autor

class StatusTrabalho(Enum):
    SUBMETIDO = "Submetido"
    EM_AVALIACAO = "Em avaliacao"
    APROVADO = "Aprovado"
    REPROVADO = "Reprovado"

class AreaTematica(Enum):
    DESENVOLVIMENTO_WEB = "Desenvolvimento Web"
    INTELIGENCIA_ARTIFICIAL = "Inteligencia Artificial"
    ENGENHARIA_SOFTWARE = "Engenharia de Software"
    REDES_E_SEGURANCA = "Redes e Segurança"
    BANCO_DE_DADOS = "Banco de dados"

class TrabalhoAcademico:
    def __init__(self, id: int, titulo: str, resumo: str, area_tematica : AreaTematica, status: StatusTrabalho = StatusTrabalho.SUBMETIDO, nota_final: Optional[float] = None, parecer: str ="") -> None:
        self.__id = id
        self.__titulo = titulo
        self.__resumo = resumo
        self.__area_tematica = area_tematica
        self.__status = status
        self.__nota_final = nota_final
        self.__parecer = parecer
        self.__autores : list["Autor"] = []
        self.__avaliador: Optional["Avaliador"] = None

    @property
    def id(self) -> int:
        return self.__id

    @property
    def titulo(self) -> str:
        return self.__titulo

    @property
    def resumo(self) -> str:
        return self.__resumo

    @property
    def area_tematica(self) -> AreaTematica:
        return self.__area_tematica

    @property
    def status(self) -> StatusTrabalho:
        return self.__status

    @property
    def nota_final(self) -> Optional[float]:
        return self.__nota_final

    @property
    def parecer(self) -> str:
        return self.__parecer

    @property
    def autores(self) -> list["Autor"]:
        return list(self.__autores)

    @property
    def avaliador(self) -> Optional["Avaliador"]:
        return self.__avaliador

    def adicionar_autor(self, autor: "Autor") -> None:
        if autor in self.__autores:
            raise ValueError("O autor já está associado ao trabalho")
        self.__autores.append(autor)

    def atribuir_avaliador(self, avaliador: "Avaliador") -> None:
        if avaliador in self.__autores:
            raise ValueError("Um autor não pode avaliar o próprio trabalho")

        if self.__avaliador is not None:
            raise ValueError("O trabalho já possui um avaliador")

        self.__avaliador = avaliador
        self.__status = StatusTrabalho.EM_AVALIACAO

    def registrar_avaliacao(self, nota: float, parecer: str) -> None:
        if self.__avaliador is None:
            raise ValueError("O trabalho ainda não tem avaliador")

        if self.__status is not StatusTrabalho.EM_AVALIACAO:
            raise ValueError("O trabalho não está em avaliação")

        if not 0 <= nota <= 100:
            raise ValueError("A nota deve estar entre 0 e 100")

        self.__nota_final = nota
        self.__parecer = parecer
        self.__status = (
            StatusTrabalho.APROVADO 
            if nota >= 70 
            else StatusTrabalho.REPROVADO
        )

    def esta_aprovado(self) -> bool:
        return self.__status is StatusTrabalho.APROVADO


