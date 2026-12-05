from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .atividade import Atividade
    from .participante import Ouvinte


class Inscricao:
    def __init__(
        self, ouvinte: "Ouvinte", atividade: "Atividade", data_inscricao: datetime
    ) -> None:
        self.__ouvinte = ouvinte
        self.__atividade = atividade
        self.__data_inscricao = data_inscricao
        self.__presente = False

    @property
    def ouvinte(self) -> "Ouvinte":
        return self.__ouvinte

    @property
    def atividade(self) -> "Atividade":
        return self.__atividade

    @property
    def data_inscricao(self) -> datetime:
        return self.__data_inscricao

    @property
    def presente(self) -> bool:
        return self.__presente

    def registrar_presenca(self) -> None:
        self.__presente = True

    def validar_frequencia(self) -> bool:
        return self.__presente
