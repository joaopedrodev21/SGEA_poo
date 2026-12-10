from datetime import date
from typing import TYPE_CHECKING

from .atividade import Atividade

if TYPE_CHECKING:
    from .trabalho_academico import TrabalhoAcademico


class Evento:
    """Evento acadêmico com programação de atividades e submissão de trabalhos."""

    def __init__(
        self,
        nome: str,
        edicao: str,
        data_inicio: date,
        data_fim: date,
        prazo_submissao: date,
    ) -> None:
        """Cria o evento, recusando datas de início, fim ou prazo incoerentes."""
        if data_inicio > data_fim:
            raise ValueError("A data de início não pode ser posterior à data de fim")
        if prazo_submissao > data_fim:
            raise ValueError(
                "O prazo de submissão não pode ser posterior ao fim do evento"
            )
        self.__nome = nome
        self.__edicao = edicao
        self.__data_inicio = data_inicio
        self.__data_fim = data_fim
        self.__prazo_submissao = prazo_submissao
        self.__atividades: list[Atividade] = []
        self.__trabalhos: list["TrabalhoAcademico"] = []

    @property
    def nome(self) -> str:
        """Nome do evento."""
        return self.__nome

    @property
    def edicao(self) -> str:
        """Edição que identifica o evento."""
        return self.__edicao

    @property
    def data_inicio(self) -> date:
        """Primeiro dia do evento."""
        return self.__data_inicio

    @property
    def data_fim(self) -> date:
        """Último dia do evento."""
        return self.__data_fim

    @property
    def prazo_submissao(self) -> date:
        """Último dia para submeter trabalhos."""
        return self.__prazo_submissao

    @property
    def atividades(self) -> list[Atividade]:
        """Cópia da programação do evento."""
        return list(self.__atividades)

    @property
    def trabalhos(self) -> list["TrabalhoAcademico"]:
        """Cópia dos trabalhos submetidos ao evento."""
        return list(self.__trabalhos)

    def adicionar_atividade(self, atividade: Atividade) -> None:
        """Inclui uma atividade na programação; recusa a mesma atividade duas vezes."""
        if atividade in self.__atividades:
            raise ValueError("A atividade já foi adicionada")
        self.__atividades.append(atividade)

    def receber_submissao(self, trabalho: "TrabalhoAcademico") -> None:
        """Recebe um trabalho; recusa se o prazo passou ou se o trabalho já foi recebido."""
        if date.today() > self.__prazo_submissao:
            raise ValueError("O prazo de submissão já passou")
        if trabalho in self.__trabalhos:
            raise ValueError("O trabalho já foi submetido")
        self.__trabalhos.append(trabalho)

    def listar_atividades_disponiveis(self) -> list[Atividade]:
        """Retorna as atividades que ainda têm vagas."""
        return [
            atividade
            for atividade in self.__atividades
            if atividade.vagas_disponiveis() > 0
        ]
