from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from .certificado import(
    Certificado,
    CertificadoAvaliacao,
    CertificadoParticipacao,
    CertificadoTrabalho,
)
from .trabalho_academico import TrabalhoAcademico, AreaTematica
if TYPE_CHECKING:
    from .evento import Evento
    from .inscricao import Inscricao

# Classes abstratas
class Papel(ABC):
    def __init__(self):
        self._participante: Optional[Participante] = None

    def vincular_participante(self, participante: Participante) -> None:
        self._participante = participante

    @abstractmethod
    def obter_tipo_participacao(self) -> str:
        pass

    @abstractmethod
    def emitir_certificados(self) -> list[Certificado]:
        pass

class Participante:
    def __init__(self, id: int, nome: str, email: str, cpf: str, papel: Papel) -> None:
        self.__id = id
        self.__nome = nome
        self.__email = email
        self.__cpf = cpf
        self.__papeis: list[Papel] = []
        self.__certificados: list[Certificado] = []
        self.adicionar_papel(papel)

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
        papel.vincular_participante(self)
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
    def __init__(self, instituicao: str, possui_notebook: bool = True) -> None:
        super().__init__()
        self.__instituicao = instituicao
        self.__possui_notebook = possui_notebook
        self.__inscricoes: list[Inscricao] = []

    @property
    def instituicao(self) -> str:
        return self.__instituicao

    @property
    def possui_notebook(self) -> bool:
        return self.__possui_notebook

    @property
    def inscricoes(self) ->  list[Inscricao]:
        return list(self.__inscricoes)

    def registrar_inscricao(self, inscricao: Inscricao) -> None:
        if inscricao not in self.__inscricoes:
            self.__inscricoes.append(inscricao)

    def obter_tipo_participacao(self):
        return "Ouvinte"

    def emitir_certificados(self):
        if not self._participante:
            return []

        novos: list[Certificado] = []
        for inscricao in self.__inscricoes:
            if inscricao.validar_frequencia():
                cod =  f"CERT-OUV-{self._participante.id}-{inscricao.atividade.codigo}"
                cert = CertificadoParticipacao(
                    codigo_validacao=cod,
                    data_emissao=datetime.now(),
                    participante=self._participante,
                    carga_horaria=inscricao.atividade.carga_horaria,
                )
                novos.append(cert)
        return novos

class Avaliador(Papel):
    def __init__(self, area_especialidade : AreaTematica, titulacao: str) -> None:
        super().__init__()
        self.__area_especialidade = area_especialidade
        self.__titulacao = titulacao
        self.__trabalhos_avaliados: list[TrabalhoAcademico] = []

    @property
    def area_especialidade(self)  -> AreaTematica:
        return self.__area_especialidade

    @property
    def titulacao(self) -> str:
        return self.__titulacao

    @property
    def trabalhos_avaliados(self) -> list[TrabalhoAcademico]:
        return list(self.__trabalhos_avaliados)

    def avaliar_trabalho(self, trabalho: TrabalhoAcademico, nota: float, parecer: str):
        if trabalho.avaliador is not self:
            raise ValueError("Este avaliador não foi designado para o trabalho")

        trabalho.registrar_avaliacao(nota, parecer)

        if trabalho not in self.__trabalhos_avaliados:
            self.__trabalhos_avaliados.append(trabalho)

    def obter_tipo_participacao(self):
        return "Avaliador"

    def emitir_certificados(self):
        if not self._participante:
            return []

        novos: list[Certificado] = []
        for trabalho in self.__trabalhos_avaliados:
            cod =  f"CERT-AVA-{self._participante.id}-{trabalho.id}"
            cert = CertificadoAvaliacao(
                codigo_validacao=cod,
                data_emissao=datetime.now(),
                participante=self._participante,
                titulo_trabalho_avaliado=trabalho.titulo,
                )
            novos.append(cert)
        return novos

class Autor(Papel):
    def __init__(self, orcid: str) -> None:
        super().__init__()
        self.__orcid = orcid
        self.__trabalhos: list[TrabalhoAcademico] = []

    @property
    def orcid(self):
        return self.__orcid

    @property
    def trabalhos(self) -> list[TrabalhoAcademico]:
        return list(self.__trabalhos)
    
    def submeter_trabalho(self, evento: Evento, trabalho: TrabalhoAcademico) -> None:
        evento.receber_submissao(trabalho)
        trabalho.adicionar_autor(self)
        if trabalho not in self.__trabalhos:
            self.__trabalhos.append(trabalho)


    def obter_tipo_participacao(self):
        return "Autor"

    def emitir_certificados(self):
        if not self._participante:
            return []

        novos: list[Certificado] = []
        for trabalho in self.__trabalhos:
            if trabalho.esta_aprovado():
                cod =  f"CERT-AUT-{self._participante.id}-{trabalho.id}"
                cert = CertificadoTrabalho(
                    codigo_validacao=cod,
                    data_emissao=datetime.now(),
                    participante=self._participante,
                    titulo_trabalho=trabalho.titulo,
                )
                novos.append(cert)
        return novos