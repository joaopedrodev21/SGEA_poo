from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .participante import Participante


class Certificado(ABC):
    """Documento emitido a um participante, identificado por um código de validação."""

    def __init__(
        self, codigo_validacao: str, data_emissao: datetime, participante: "Participante"
    ):
        """Cria o certificado e o registra no participante."""
        self.__codigo_validacao = codigo_validacao
        self.__data_emissao = data_emissao
        self.__participante = participante
        participante.adicionar_certificado(self)

    @property
    def codigo_validacao(self) -> str:
        """Código único usado para conferir o certificado."""
        return self.__codigo_validacao

    @property
    def data_emissao(self) -> datetime:
        """Data e hora da emissão."""
        return self.__data_emissao

    @property
    def participante(self) -> "Participante":
        """Participante que recebe o certificado."""
        return self.__participante

    @abstractmethod
    def gerar_texto(self) -> str:
        """Retorna o texto do certificado, uma informação por linha."""


class CertificadoTrabalho(Certificado):
    """Certificado do autor de um trabalho acadêmico aprovado."""

    def __init__(
        self,
        codigo_validacao: str,
        data_emissao: datetime,
        participante: "Participante",
        titulo_trabalho: str,
    ) -> None:
        """Cria o certificado com o título do trabalho aprovado."""
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__titulo_trabalho = titulo_trabalho

    @property
    def titulo_trabalho(self) -> str:
        """Título do trabalho aprovado."""
        return self.__titulo_trabalho

    def gerar_texto(self) -> str:
        """Retorna o texto do certificado de trabalho acadêmico."""
        p = self.participante
        return (
            "CERTIFICADO DE TRABALHO ACADÊMICO\n"
            f"Participante: {p.nome}\n"
            f"Trabalho: {self.__titulo_trabalho}\n"
            f"Código de validação: {self.codigo_validacao}\n"
            f"Data de emissão: {self.data_emissao:%d/%m/%Y %H:%M}"
        )


class CertificadoParticipacao(Certificado):
    """Certificado do ouvinte que compareceu a uma atividade."""

    def __init__(
        self,
        codigo_validacao: str,
        data_emissao: datetime,
        participante: "Participante",
        carga_horaria: int,
    ) -> None:
        """Cria o certificado com a carga horária da atividade."""
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__carga_horaria = carga_horaria

    @property
    def carga_horaria(self) -> int:
        """Horas de participação certificadas."""
        return self.__carga_horaria

    def gerar_texto(self) -> str:
        """Retorna o texto do certificado de participação."""
        p = self.participante
        return (
            "CERTIFICADO DE PARTICIPAÇÃO\n"
            f"Participante: {p.nome}\n"
            f"Carga horária: {self.__carga_horaria}h\n"
            f"Código de validação: {self.codigo_validacao}\n"
            f"Data de emissão: {self.data_emissao:%d/%m/%Y %H:%M}"
        )


class CertificadoAvaliacao(Certificado):
    """Certificado do avaliador que concluiu a avaliação de um trabalho."""

    def __init__(
        self,
        codigo_validacao: str,
        data_emissao: datetime,
        participante: "Participante",
        titulo_trabalho_avaliado: str,
    ) -> None:
        """Cria o certificado com o título do trabalho avaliado."""
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__titulo_trabalho_avaliado = titulo_trabalho_avaliado

    @property
    def titulo_trabalho_avaliado(self) -> str:
        """Título do trabalho avaliado."""
        return self.__titulo_trabalho_avaliado

    def gerar_texto(self) -> str:
        """Retorna o texto do certificado de avaliação."""
        p = self.participante
        return (
            "CERTIFICADO DE AVALIAÇÃO\n"
            f"Avaliador: {p.nome}\n"
            f"Trabalho avaliado: {self.__titulo_trabalho_avaliado}\n"
            f"Código de validação: {self.codigo_validacao}\n"
            f"Data de emissão: {self.data_emissao:%d/%m/%Y %H:%M}"
        )
