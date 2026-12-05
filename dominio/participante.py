from abc import ABC, abstractmethod
from typing import List, TYPE_CHECKING
from .certificado import Certificado

# Classes abstratas 
class Papel(ABC):
    @abstractmethod
    def obter_tipo_participacao(self) -> str:
        pass

    @abstractmethod
    def emitir_certificados(self) -> List[Certificado]:
        pass

class Participante:
    def __init__(self, id: int, nome: str, email: str, cpf: str, papel: Papel):
        self.__id = id
        self.__nome = nome
        self.__email = email
        self.__cpf = cpf 
        self.__papeis: List[Papel] = [papel]
        self.__certificados: List[Certificado] = []     

    # Propriedades de leitura
    @property
    def id(self) -> int:
        return self.__id

    @property
    def nome(self) -> str:
        return self.__nome

    @property
    def email(self) -> str:
        return self.__email

    @property
    def cpf(self) -> str:
        return self.__cpf

    @property
    def papeis(self) -> List[Papel]:
        return list(self.__papeis)

    @property
    def certificados(self) -> List[Certificado]:
        return list(self.__certificados)

    def adicionar_papel(self, papel: Papel) -> None:
        """
        Adiciona um papel ao participante.
        Restrição do diagrama: um participante não pode ter dois papéis do mesmo tipo.
        """
        tipo_novo = papel.obter_tipo_participacao()
        for papel_existente in self.__papeis:
            if papel_existente.obter_tipo_participacao() == tipo_novo:
                raise ValueError(
                    f"O participante '{self.__nome}' já possui um papel do tipo "
                    f"'{tipo_novo}'. Não é permitido ter dois papéis do mesmo tipo."
                )
        self.__papeis.append(papel)

    def adicionar_certificado(self, certificado: Certificado) -> None:
        if certificado.participante is not self:
            raise ValueError("Certificate belongs to another participant")
        if certificado not in self.__certificados:
            self.__certificados.append(certificado)

    def emitir_certificados(self) -> List[Certificado]:
        for papel in self.__papeis:
            for certificado in papel.emitir_certificados():
                self.adicionar_certificado(certificado)
        return self.certificados
