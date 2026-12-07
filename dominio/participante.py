from __future__ import annotations
from abc import ABC, abstractmethod
from .certificado import Certificado
from .trabalho_academico import TrabalhoAcademico, AreaTematica
from .evento import Evento

# Classes abstratas
class Papel(ABC):
    @abstractmethod
    def obter_tipo_participacao(self) -> str:
        pass

    @abstractmethod
    def emitir_certificados(self) -> list[Certificado]:
        pass

class Participante:
    def __init__(self, id: int, nome: str, email: str, cpf: str, papel: Papel):
        self.__id = id
        self.__nome = nome
        self.__email = email
        self.__cpf = cpf
        self.__papeis: list[Papel] = [papel]
        self.__certificados: list[Certificado] = []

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
    def papeis(self) -> list[Papel]:
        return list(self.__papeis)

    @property
    def certificados(self) -> list[Certificado]:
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
            raise ValueError("O certificado pertence a outro participante")
        if certificado not in self.__certificados:
            self.__certificados.append(certificado)

    def emitir_certificados(self) -> list[Certificado]:
        for papel in self.__papeis:
            for certificado in papel.emitir_certificados():
                self.adicionar_certificado(certificado)
        return self.certificados   

class Ouvinte(Papel):
    def __init__(self, instituicao: str):
        self.__instituicao = instituicao

    @property
    def instituicao(self) -> str:
        return self.__instituicao

    def obter_tipo_participacao(self):
        return "Ouvinte"

    def emitir_certificados(self):
        return []

class Avaliador(Papel):
    def __init__(self, area_especialidade : AreaTematica, titulacao: str):
        self.__area_especialidade = area_especialidade
        self.__titulacao = titulacao

    @property
    def area_especialidade(self):
        return self.__area_especialidade

    @property
    def titulacao(self):
        return self.__titulacao

    def avaliar_trabalho(self, trabalho: TrabalhoAcademico, nota: float, parecer: str):
        if trabalho.avaliador is not self:
            raise ValueError("Este avaliador não foi designado para o trabalho")

        trabalho.registrar_avaliacao(nota, parecer)

    def obter_tipo_participacao(self):
        return "Avaliador"

    def emitir_certificados(self):
        return []

class Autor(Papel):
    def __init__(self, orcid: str):
        self.__orcid = orcid

    @property
    def orcid(self):
        return self.__orcid

    def submeter_trabalho(self, evento: Evento, trabalho: TrabalhoAcademico):
        evento.receber_submissao(trabalho)
        trabalho.adicionar_autor(self)


    def obter_tipo_participacao(self):
        return "Autor"

    def emitir_certificados(self):
        return []