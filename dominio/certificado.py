from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .participante import Participante


class Certificado(ABC):
    def __init__(
        self, codigo_validacao: str, data_emissao: datetime, participante: "Participante"
    ):
        self.__codigo_validacao = codigo_validacao
        self.__data_emissao = data_emissao
        self.__participante = participante
        participante.adicionar_certificado(self)

    # Propriedades de leitura
    @property
    def codigo_validacao(self) -> str:
        return self.__codigo_validacao

    @property
    def data_emissao(self) -> datetime:
        return self.__data_emissao

    @property
    def participante(self) -> "Participante":
        return self.__participante

    @abstractmethod
    def gerar_texto(self) -> str:
        pass


class CertificadoTrabalho(Certificado):
    def __init__(
        self,
        codigo_validacao: str,
        data_emissao: datetime,
        participante: "Participante",
        titulo_trabalho: str,
    ) -> None:
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__titulo_trabalho = titulo_trabalho

    @property
    def titulo_trabalho(self) -> str:
        return self.__titulo_trabalho

    def gerar_texto(self) -> str:
        p = self.participante
        return (
            "CERTIFICADO DE TRABALHO ACADÊMICO\n"
            f"Participante: {p.nome}\n"
            f"Trabalho: {self.__titulo_trabalho}\n"
            f"Código de validação: {self.codigo_validacao}\n"
            f"Data de emissão: {self.data_emissao:%d/%m/%Y %H:%M}"
        )


class CertificadoParticipacao(Certificado):
    def __init__(
        self,
        codigo_validacao: str,
        data_emissao: datetime,
        participante: "Participante",
        carga_horaria: int,
    ) -> None:
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__carga_horaria = carga_horaria

    @property
    def carga_horaria(self) -> int:
        return self.__carga_horaria

    def gerar_texto(self) -> str:
        p = self.participante
        return (
            "CERTIFICADO DE PARTICIPAÇÃO\n"
            f"Participante: {p.nome}\n"
            f"Carga horária: {self.__carga_horaria}h\n"
            f"Código de validação: {self.codigo_validacao}\n"
            f"Data de emissão: {self.data_emissao:%d/%m/%Y %H:%M}"
        )


class CertificadoAvaliacao(Certificado):
    def __init__(
        self,
        codigo_validacao: str,
        data_emissao: datetime,
        participante: "Participante",
        titulo_trabalho_avaliado: str,
    ) -> None:
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__titulo_trabalho_avaliado = titulo_trabalho_avaliado

    @property
    def titulo_trabalho_avaliado(self) -> str:
        return self.__titulo_trabalho_avaliado

    def gerar_texto(self) -> str:
        p = self.participante
        return (
            "CERTIFICADO DE AVALIAÇÃO\n"
            f"Avaliador: {p.nome}\n"
            f"Trabalho avaliado: {self.__titulo_trabalho_avaliado}\n"
            f"Código de validação: {self.codigo_validacao}\n"
            f"Data de emissão: {self.data_emissao:%d/%m/%Y %H:%M}"
        )
