from abc import ABC, abstractmethod
from typing import List 
from .certificado import Certificado

# Classes abstratas 
class Papel(ABC):
    @abstractmethod
    def obter_tipo_participacao(self): 
        pass

    @abstractmethod
    def emitir_certificados(self): 
        pass

class Participante:
    def __init__(self, id: int, nome: str, email: str, cpf: int):
        self.__id = id
        self.__nome = nome
        self.__email = email
        self.__cpf = cpf 
        self.__papeis: List[Papel] = []
        self.__certificados: List[Certificado] = []

    def adicionar_papel(self, papel: Papel):
        pass  

    def adicionar_certificado(self, certificado: Certificado) -> None:
        self.__certificados.append(certificado)

    def emitir_certificados(self):
        pass 


        