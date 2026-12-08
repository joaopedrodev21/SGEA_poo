from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING

from .inscricao import Inscricao

if TYPE_CHECKING:
    from .participante import Ouvinte


class Atividade(ABC):
    def __init__(
        self,
        codigo: int,
        titulo: str,
        data_hora: datetime,
        carga_horaria: int,
        vagas_totais: int,
    ) -> None:
        self.__codigo = codigo
        self.__titulo = titulo
        self.__data_hora = data_hora
        self.__carga_horaria = carga_horaria
        self.__vagas_totais = vagas_totais
        self.__inscricoes: list[Inscricao] = []

    @property
    def codigo(self) -> int:
        return self.__codigo

    @property
    def titulo(self) -> str:
        return self.__titulo

    @property
    def data_hora(self) -> datetime:
        return self.__data_hora

    @property
    def carga_horaria(self) -> int:
        return self.__carga_horaria

    @property
    def vagas_totais(self) -> int:
        return self.__vagas_totais

    @property
    def inscricoes(self) -> list[Inscricao]:
        return list(self.__inscricoes)

    def vagas_disponiveis(self) -> int:
        return self.__vagas_totais - len(self.__inscricoes)

    @abstractmethod
    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool: ...

    def inscrever(self, ouvinte: "Ouvinte") -> Inscricao:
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
        super().__init__(codigo, titulo, data_hora, carga_horaria, vagas_totais)
        self.__palestrante = palestrante
        self.__auditorio = auditorio

    @property
    def palestrante(self) -> str:
        return self.__palestrante

    @property
    def auditorio(self) -> str:
        return self.__auditorio

    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool:
        return True


class Oficina(Atividade):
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
        super().__init__(codigo, titulo, data_hora, carga_horaria, vagas_totais)
        self.__facilitador = facilitador
        self.__material_necessario = material_necessario

    @property
    def facilitador(self) -> str:
        return self.__facilitador

    @property
    def material_necessario(self) -> str:
        return self.__material_necessario

    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool:
        return True


class Minicurso(Atividade):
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
        super().__init__(codigo, titulo, data_hora, carga_horaria, vagas_totais)
        self.__instrutor = instrutor
        self.__laboratorio = laboratorio
        self.__exige_notebook = exige_notebook

    @property
    def instrutor(self) -> str:
        return self.__instrutor

    @property
    def laboratorio(self) -> str:
        return self.__laboratorio

    @property
    def exige_notebook(self) -> bool:
        return self.__exige_notebook

    def verificar_elegibilidade(self, ouvinte: "Ouvinte") -> bool:
        if self.__exige_notebook and hasattr(ouvinte, "possui_notebook"):
            return ouvinte.possui_notebook
        return True 
