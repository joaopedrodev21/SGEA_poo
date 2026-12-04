from abc import ABC, abstractmethod
from datetime import datetime

# Classes abstratas 
class Papel(ABC):
    def obter_tipo_participacao(): 
        pass

    @abstractmethod
    def emitir_certificados(self): 
        pass

class Certificado(ABC):
    def __init__(self, codigo_validacao: str, data_emissao: datetime ):
        self.__codigo_validacao = codigo_validacao
        self.__data_emissao = data_emissao
        
class CertificadoTrabalho(Certificado):
    def __init__(self, titulo_trabalho: str):
        self.__titulo_trabalho = titulo_trabalho

    def gerar_texto(self): 
        pass 

class CertificadoParticipacao(Certificado):
    def __init__(self, carga_horaria: int):
        self.__carga_horaria = carga_horaria

class CertificadoAvaliacao(Certificado):
    def __init__(self, titulo_trabalho_avaliado: str):
        self.__titulo_trabalho_avaliado = titulo_trabalho_avaliado

    def gerar_texto(self):
        pass 
        
class Participante(Papel):
    def __init__(self, id: int, nome: str, email: str, cpf: int):
        self.__id = id
        self.__nome = nome
        self.__email = email
        self.__cpf = cpf 

    def adicionar_papel(self, papel: Papel):
        pass  

    def emitir_certificados(self):
        return super().emitir_certificados()


        