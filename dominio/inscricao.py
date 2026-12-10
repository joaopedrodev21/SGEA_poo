from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .atividade import Atividade
    from .participante import Ouvinte


class Inscricao:
    """Vínculo entre um ouvinte e uma atividade, com o controle de presença."""

    def __init__(
        self, ouvinte: "Ouvinte", atividade: "Atividade", data_inscricao: datetime
    ) -> None:
        """Cria a inscrição do ouvinte na atividade, ainda sem presença registrada."""
        self.__ouvinte = ouvinte
        self.__atividade = atividade
        self.__data_inscricao = data_inscricao
        self.__presente = False

    @property
    def ouvinte(self) -> "Ouvinte":
        """Ouvinte inscrito."""
        return self.__ouvinte

    @property
    def atividade(self) -> "Atividade":
        """Atividade em que o ouvinte se inscreveu."""
        return self.__atividade

    @property
    def data_inscricao(self) -> datetime:
        """Data e hora em que a inscrição foi feita."""
        return self.__data_inscricao

    @property
    def presente(self) -> bool:
        """Indica se a presença do ouvinte já foi registrada."""
        return self.__presente

    def registrar_presenca(self) -> None:
        """Marca que o ouvinte compareceu à atividade."""
        self.__presente = True

    def cancelar_presenca(self) -> None:
        """Desfaz a presença registrada por engano."""
        self.__presente = False

    def validar_frequencia(self) -> bool:
        """Retorna se a frequência dá direito ao certificado de participação."""
        return self.__presente
