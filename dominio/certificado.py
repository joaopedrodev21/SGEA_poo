from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .partipante import Participante

class Certificado(ABC):
    def __init__(self, codigo_validacao: str, data_emissao: datetime, participante: "Participante" ):
        self.__codigo_validacao = codigo_validacao
        self.__data_emissao = data_emissao
        self.__participante = participante

    @abstractmethod
    def gerar_texto(self):
        pass
        
class CertificadoTrabalho(Certificado):
    def __init__(self, codigo_validacao, data_emissao: datetime, participante: "Participante", titulo_trabalho: str) -> None:
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__titulo_trabalho = titulo_trabalho

    def gerar_texto(self):
        pass

class CertificadoParticipacao(Certificado):
    def __init__(self, codigo_validacao: str, data_emissao: datetime, participante: "Participante", carga_horaria: int) -> None:
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__carga_horaria = carga_horaria

    def gerar_texto(self):
        pass

class CertificadoAvaliacao(Certificado):
    def __init__(self, codigo_validacao:str, data_emissao: datetime, participante: Participante, titulo_trabalho_avaliado: str) -> None:
        super().__init__(codigo_validacao, data_emissao, participante)
        self.__titulo_trabalho_avaliado = titulo_trabalho_avaliado

    def gerar_texto(self):
        pass 