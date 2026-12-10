from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from .certificado import(
    Certificado,
    CertificadoAvaliacao,
    CertificadoParticipacao,
    CertificadoTrabalho,
)
from .evento import Evento
from .trabalho_academico import TrabalhoAcademico, AreaTematica
if TYPE_CHECKING:
    from .atividade import Atividade
    from .inscricao import Inscricao


class Papel(ABC):
    """Função que um participante exerce no evento."""

    def __init__(self):
        """Cria o papel ainda sem participante vinculado."""
        self._participante: Optional[Participante] = None

    @property
    def participante(self) -> Optional[Participante]:
        """Participante que exerce o papel."""
        return self._participante

    def vincular_participante(self, participante: Participante) -> None:
        """Liga o papel ao participante que o exerce."""
        self._participante = participante

    @abstractmethod
    def obter_tipo_participacao(self) -> str:
        """Retorna o nome do papel, como 'Ouvinte' ou 'Autor'."""

    @abstractmethod
    def emitir_certificados(self) -> list[Certificado]:
        """Retorna os certificados a que o papel dá direito."""


class Participante:
    """Pessoa cadastrada no sistema, que exerce um ou mais papéis."""

    def __init__(self, id: int, nome: str, email: str, cpf: str, papel: Papel) -> None:
        """Cria o participante com o seu primeiro papel."""
        self.__id = id
        self.__nome = nome
        self.__email = email
        self.__cpf = cpf
        self.__papeis: list[Papel] = []
        self.__certificados: list[Certificado] = []
        self.adicionar_papel(papel)

    @property
    def id(self) -> int:
        """Identificador único do participante."""
        return self.__id

    @property
    def nome(self) -> str:
        """Nome completo."""
        return self.__nome

    @property
    def email(self) -> str:
        """E-mail, usado no login."""
        return self.__email

    @property
    def cpf(self) -> str:
        """CPF, usado no login."""
        return self.__cpf

    @property
    def papeis(self) -> list[Papel]:
        """Cópia da lista de papéis."""
        return list(self.__papeis)

    @property
    def certificados(self) -> list[Certificado]:
        """Cópia da lista de certificados recebidos."""
        return list(self.__certificados)

    def adicionar_papel(self, papel: Papel) -> None:
        """Adiciona um papel; não é permitido ter dois papéis do mesmo tipo."""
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
        """Guarda um certificado deste participante; recusa o de outro e ignora repetidos."""
        if certificado.participante is not self:
            raise ValueError("O certificado pertence a outro participante")
        if certificado not in self.__certificados:
            self.__certificados.append(certificado)

    def emitir_certificados(self) -> list[Certificado]:
        """Pede os certificados a cada papel e retorna todos os recebidos."""
        for papel in self.__papeis:
            for certificado in papel.emitir_certificados():
                self.adicionar_certificado(certificado)
        return self.certificados


class Ouvinte(Papel):
    """Papel de quem assiste e se inscreve nas atividades."""

    def __init__(self, instituicao: str, possui_notebook: bool = True) -> None:
        """Cria o ouvinte com a instituição e a informação do notebook."""
        super().__init__()
        self.__instituicao = instituicao
        self.__possui_notebook = possui_notebook
        self.__inscricoes: list[Inscricao] = []

    @property
    def instituicao(self) -> str:
        """Instituição de origem."""
        return self.__instituicao

    @property
    def possui_notebook(self) -> bool:
        """Indica se o ouvinte tem notebook para levar aos minicursos."""
        return self.__possui_notebook

    @property
    def inscricoes(self) ->  list[Inscricao]:
        """Cópia da lista de inscrições."""
        return list(self.__inscricoes)

    def registrar_inscricao(self, inscricao: Inscricao) -> None:
        """Guarda uma inscrição do ouvinte; ignora se já estiver guardada."""
        if inscricao not in self.__inscricoes:
            self.__inscricoes.append(inscricao)

    def obter_tipo_participacao(self):
        """Retorna 'Ouvinte'."""
        return "Ouvinte"

    def codigo_certificado(self, inscricao: Inscricao) -> str:
        """Código de validação do certificado de participação de uma inscrição."""
        return f"CERT-OUV-{self._participante.id}-{inscricao.atividade.codigo}"

    def emitir_certificados(self):
        """Emite um certificado de participação por inscrição com presença."""
        if not self._participante:
            return []

        novos: list[Certificado] = []
        for inscricao in self.__inscricoes:
            if inscricao.validar_frequencia():
                cert = CertificadoParticipacao(
                    codigo_validacao=self.codigo_certificado(inscricao),
                    data_emissao=datetime.now(),
                    participante=self._participante,
                    carga_horaria=inscricao.atividade.carga_horaria,
                )
                novos.append(cert)
        return novos


class Avaliador(Papel):
    """Papel de quem avalia trabalhos acadêmicos."""

    def __init__(self, area_especialidade : AreaTematica, titulacao: str) -> None:
        """Cria o avaliador com a área de especialidade e a titulação."""
        super().__init__()
        self.__area_especialidade = area_especialidade
        self.__titulacao = titulacao
        self.__trabalhos_avaliados: list[TrabalhoAcademico] = []

    @property
    def area_especialidade(self)  -> AreaTematica:
        """Área em que o avaliador é especialista."""
        return self.__area_especialidade

    @property
    def titulacao(self) -> str:
        """Titulação acadêmica."""
        return self.__titulacao

    @property
    def trabalhos_avaliados(self) -> list[TrabalhoAcademico]:
        """Cópia da lista de trabalhos já avaliados."""
        return list(self.__trabalhos_avaliados)

    def avaliar_trabalho(self, trabalho: TrabalhoAcademico, nota: float, parecer: str):
        """Registra nota e parecer em um trabalho designado a este avaliador."""
        if trabalho.avaliador is not self:
            raise ValueError("Este avaliador não foi designado para o trabalho")

        trabalho.registrar_avaliacao(nota, parecer)
        self.registrar_trabalho_avaliado(trabalho)

    def registrar_trabalho_avaliado(self, trabalho: TrabalhoAcademico) -> None:
        """Guarda um trabalho já avaliado; ignora se já estiver guardado."""
        if trabalho not in self.__trabalhos_avaliados:
            self.__trabalhos_avaliados.append(trabalho)

    def obter_tipo_participacao(self):
        """Retorna 'Avaliador'."""
        return "Avaliador"

    def emitir_certificados(self):
        """Emite um certificado de avaliação por trabalho avaliado."""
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
    """Papel de quem submete trabalhos acadêmicos."""

    def __init__(self, orcid: str) -> None:
        """Cria o autor com o ORCID."""
        super().__init__()
        self.__orcid = orcid
        self.__trabalhos: list[TrabalhoAcademico] = []

    @property
    def orcid(self):
        """Identificador ORCID do pesquisador."""
        return self.__orcid

    @property
    def trabalhos(self) -> list[TrabalhoAcademico]:
        """Cópia da lista de trabalhos do autor."""
        return list(self.__trabalhos)

    def submeter_trabalho(self, evento: Evento, trabalho: TrabalhoAcademico) -> None:
        """Submete o trabalho ao evento, dentro do prazo, e passa a ser seu autor."""
        evento.receber_submissao(trabalho)
        trabalho.adicionar_autor(self)
        self.registrar_trabalho(trabalho)

    def registrar_trabalho(self, trabalho: TrabalhoAcademico) -> None:
        """Associa um trabalho já submetido a este autor; ignora se já estiver associado."""
        if self not in trabalho.autores:
            trabalho.adicionar_autor(self)
        if trabalho not in self.__trabalhos:
            self.__trabalhos.append(trabalho)

    def obter_tipo_participacao(self):
        """Retorna 'Autor'."""
        return "Autor"

    def emitir_certificados(self):
        """Emite um certificado de trabalho por trabalho aprovado."""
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


class Organizador(Papel):
    """Papel de quem cria eventos, monta a programação e confirma presenças."""

    def criar_evento(
        self,
        nome: str,
        edicao: str,
        data_inicio: date,
        data_fim: date,
        prazo_submissao: date,
    ) -> Evento:
        """Cria um novo evento com as datas informadas."""
        return Evento(nome, edicao, data_inicio, data_fim, prazo_submissao)

    def adicionar_atividade(self, evento: Evento, atividade: Atividade) -> None:
        """Inclui uma atividade na programação do evento."""
        evento.adicionar_atividade(atividade)

    def registrar_presenca(self, inscricao: Inscricao) -> None:
        """Confirma a presença de um ouvinte inscrito em uma atividade."""
        inscricao.registrar_presenca()

    def cancelar_presenca(self, inscricao: Inscricao) -> None:
        """Desfaz a presença de um ouvinte marcada por engano."""
        inscricao.cancelar_presenca()

    def obter_tipo_participacao(self):
        """Retorna 'Organizador'."""
        return "Organizador"

    def emitir_certificados(self):
        """O organizador não recebe certificados."""
        return []
