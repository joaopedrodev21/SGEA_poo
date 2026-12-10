from enum import Enum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .participante import Avaliador, Autor


class StatusTrabalho(Enum):
    """Etapas pelas quais um trabalho passa, da submissão ao resultado."""

    SUBMETIDO = "Submetido"
    EM_AVALIACAO = "Em avaliacao"
    APROVADO = "Aprovado"
    REPROVADO = "Reprovado"


class AreaTematica(Enum):
    """Áreas em que trabalhos e avaliadores se enquadram."""

    DESENVOLVIMENTO_WEB = "Desenvolvimento Web"
    INTELIGENCIA_ARTIFICIAL = "Inteligencia Artificial"
    ENGENHARIA_SOFTWARE = "Engenharia de Software"
    REDES_E_SEGURANCA = "Redes e Segurança"
    BANCO_DE_DADOS = "Banco de dados"


class TrabalhoAcademico:
    """Trabalho submetido por autores e avaliado por um avaliador."""

    def __init__(self, id: int, titulo: str, resumo: str, area_tematica : AreaTematica, status: StatusTrabalho = StatusTrabalho.SUBMETIDO, nota_final: Optional[float] = None, parecer: str ="") -> None:
        """Cria o trabalho, por padrão com status Submetido e sem nota."""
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
        """Identificador único do trabalho."""
        return self.__id

    @property
    def titulo(self) -> str:
        """Título do trabalho."""
        return self.__titulo

    @property
    def resumo(self) -> str:
        """Resumo do trabalho."""
        return self.__resumo

    @property
    def area_tematica(self) -> AreaTematica:
        """Área temática do trabalho."""
        return self.__area_tematica

    @property
    def status(self) -> StatusTrabalho:
        """Etapa atual do trabalho."""
        return self.__status

    @property
    def nota_final(self) -> Optional[float]:
        """Nota dada pelo avaliador, ou None antes da avaliação."""
        return self.__nota_final

    @property
    def parecer(self) -> str:
        """Comentário do avaliador."""
        return self.__parecer

    @property
    def autores(self) -> list["Autor"]:
        """Cópia da lista de autores."""
        return list(self.__autores)

    @property
    def avaliador(self) -> Optional["Avaliador"]:
        """Avaliador designado, ou None se ainda não houver."""
        return self.__avaliador

    def adicionar_autor(self, autor: "Autor") -> None:
        """Associa um autor ao trabalho; recusa o mesmo autor duas vezes."""
        if autor in self.__autores:
            raise ValueError("O autor já está associado ao trabalho")
        self.__autores.append(autor)

    def _e_autor(self, avaliador: "Avaliador") -> bool:
        """Retorna se a pessoa por trás do avaliador é um dos autores."""
        pessoa = avaliador.participante
        return any(
            autor is avaliador
            or (pessoa is not None and autor.participante is not None and autor.participante.id == pessoa.id)
            for autor in self.__autores
        )

    def atribuir_avaliador(self, avaliador: "Avaliador") -> None:
        """Designa o avaliador e coloca o trabalho em avaliação; recusa autores do trabalho e um segundo avaliador."""
        if self._e_autor(avaliador):
            raise ValueError("Um autor não pode avaliar o próprio trabalho")

        if self.__avaliador is not None:
            raise ValueError("O trabalho já possui um avaliador")

        self.__avaliador = avaliador
        self.__status = StatusTrabalho.EM_AVALIACAO

    def registrar_avaliacao(self, nota: float, parecer: str) -> None:
        """Registra nota (0 a 100) e parecer de um trabalho em avaliação; nota 70 ou mais aprova."""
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
        """Retorna se o trabalho foi aprovado."""
        return self.__status is StatusTrabalho.APROVADO
