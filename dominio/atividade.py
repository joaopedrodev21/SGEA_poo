from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING

from .inscricao import Inscricao

if TYPE_CHECKING:
    from .participante import Ouvinte


class Atividade(ABC):
    """Atividade da programação de um evento, com vagas limitadas."""

    def __init__(
        self,
        codigo: int,
        titulo: str,
        data_hora: datetime,
        carga_horaria: int,
        vagas_totais: int,
    ) -> None:
        """Cria a atividade sem nenhuma inscrição."""
        self.__codigo = codigo
        self.__titulo = titulo
        self.__data_hora = data_hora
        self.__carga_horaria = carga_horaria
        self.__vagas_totais = vagas_totais
        self.__inscricoes: list[Inscricao] = []

    @property
    def codigo(self) -> int:
        """Código único da atividade."""
        return self.__codigo

    @property
    def titulo(self) -> str:
        """Título exibido na programação."""
        return self.__titulo

    @property
    def data_hora(self) -> datetime:
        """Data e horário de início."""
        return self.__data_hora

    @property
    def carga_horaria(self) -> int:
        """Duração em horas, usada no certificado de participação."""
        return self.__carga_horaria

    @property
    def vagas_totais(self) -> int:
        """Quantidade máxima de inscrições."""
        return self.__vagas_totais

    @property
    def inscricoes(self) -> list[Inscricao]:
        """Cópia da lista de inscrições da atividade."""
        return list(self.__inscricoes)

    def vagas_disponiveis(self) -> int:
        """Retorna quantas vagas ainda podem ser preenchidas."""
        return self.__vagas_totais - len(self.__inscricoes)

    @abstractmethod
    def obter_tipo(self) -> str:
        """Retorna o nome do tipo de atividade, como 'Palestra' ou 'Oficina'."""

    @abstractmethod
    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool:
        """Retorna se o ouvinte atende aos requisitos da atividade."""

    def inscrever(self, ouvinte: "Ouvinte") -> Inscricao:
        """Inscreve o ouvinte, respeitando duplicidade, vagas e elegibilidade."""
        if any(inscricao.ouvinte is ouvinte for inscricao in self.__inscricoes):
            raise ValueError("O ouvinte já está inscrito")
        if self.vagas_disponiveis() <= 0:
            raise ValueError("Sem vagas disponíveis")
        if not self.verificar_elegibilidade(ouvinte):
            raise ValueError("O ouvinte não é elegível para esta atividade")
        inscricao = Inscricao(ouvinte, self, datetime.now())
        self.__inscricoes.append(inscricao)
        if hasattr(ouvinte, "registrar_inscricao"):
            ouvinte.registrar_inscricao(inscricao)
        return inscricao


class Palestra(Atividade):
    """Atividade expositiva apresentada por um palestrante em um auditório."""

    def __init__(
        self,
        codigo: int,
        titulo: str,
        data_hora: datetime,
        carga_horaria: int,
        vagas_totais: int,
        palestrante: str,
        auditorio: str,
    ) -> None:
        """Cria a palestra com o palestrante e o auditório."""
        super().__init__(codigo, titulo, data_hora, carga_horaria, vagas_totais)
        self.__palestrante = palestrante
        self.__auditorio = auditorio

    @property
    def palestrante(self) -> str:
        """Nome de quem apresenta a palestra."""
        return self.__palestrante

    @property
    def auditorio(self) -> str:
        """Local da palestra."""
        return self.__auditorio

    def obter_tipo(self) -> str:
        """Retorna 'Palestra'."""
        return "Palestra"

    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool:
        """Qualquer ouvinte pode assistir a uma palestra."""
        return True


class Oficina(Atividade):
    """Atividade prática conduzida por um facilitador."""

    def __init__(
        self,
        codigo: int,
        titulo: str,
        data_hora: datetime,
        carga_horaria: int,
        vagas_totais: int,
        facilitador: str,
        material_necessario: str,
    ) -> None:
        """Cria a oficina com o facilitador e o material necessário."""
        super().__init__(codigo, titulo, data_hora, carga_horaria, vagas_totais)
        self.__facilitador = facilitador
        self.__material_necessario = material_necessario

    @property
    def facilitador(self) -> str:
        """Nome de quem conduz a oficina."""
        return self.__facilitador

    @property
    def material_necessario(self) -> str:
        """Material que o ouvinte deve levar."""
        return self.__material_necessario

    def obter_tipo(self) -> str:
        """Retorna 'Oficina'."""
        return "Oficina"

    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool:
        """Qualquer ouvinte pode participar de uma oficina."""
        return True


class Minicurso(Atividade):
    """Curso curto em laboratório, que pode exigir notebook."""

    def __init__(
        self,
        codigo: int,
        titulo: str,
        data_hora: datetime,
        carga_horaria: int,
        vagas_totais: int,
        instrutor: str,
        laboratorio: str,
        exige_notebook: bool,
    ) -> None:
        """Cria o minicurso com o instrutor, o laboratório e a exigência de notebook."""
        super().__init__(codigo, titulo, data_hora, carga_horaria, vagas_totais)
        self.__instrutor = instrutor
        self.__laboratorio = laboratorio
        self.__exige_notebook = exige_notebook

    @property
    def instrutor(self) -> str:
        """Nome de quem ministra o minicurso."""
        return self.__instrutor

    @property
    def laboratorio(self) -> str:
        """Laboratório onde o minicurso acontece."""
        return self.__laboratorio

    @property
    def exige_notebook(self) -> bool:
        """Indica se o ouvinte precisa levar notebook."""
        return self.__exige_notebook

    def obter_tipo(self) -> str:
        """Retorna 'Minicurso'."""
        return "Minicurso"

    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool:
        """Recusa ouvintes sem notebook quando o minicurso exige um."""
        if self.__exige_notebook and hasattr(ouvinte, "possui_notebook"):
            return ouvinte.possui_notebook
        return True
