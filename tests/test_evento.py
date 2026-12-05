import unittest
from datetime import date, datetime, timedelta

from dominio.atividade import Palestra
from dominio.evento import Evento

HOJE = date.today()


def criar_evento(prazo_submissao=HOJE + timedelta(days=1)):
    return Evento("SGEA", "1ª", HOJE, HOJE + timedelta(days=10), prazo_submissao)


def criar_atividade(vagas=1):
    return Palestra(1, "POO", datetime(2026, 12, 10, 14, 0), 2, vagas, "Ana", "A1")


class CriacaoTest(unittest.TestCase):
    def test_recusa_inicio_posterior_ao_fim(self):
        with self.assertRaises(ValueError):
            Evento(
                "SGEA", "1ª", HOJE, HOJE - timedelta(days=1), HOJE - timedelta(days=1)
            )

    def test_recusa_prazo_de_submissao_posterior_ao_fim(self):
        with self.assertRaises(ValueError):
            Evento("SGEA", "1ª", HOJE, HOJE, HOJE + timedelta(days=1))


class AtividadesTest(unittest.TestCase):
    def test_adiciona_atividade(self):
        evento = criar_evento()
        atividade = criar_atividade()

        evento.adicionar_atividade(atividade)

        self.assertEqual(evento.atividades, [atividade])

    def test_recusa_atividade_duplicada(self):
        evento = criar_evento()
        atividade = criar_atividade()
        evento.adicionar_atividade(atividade)

        with self.assertRaises(ValueError):
            evento.adicionar_atividade(atividade)

    def test_lista_apenas_atividades_com_vagas(self):
        evento = criar_evento()
        lotada = criar_atividade(vagas=1)
        disponivel = criar_atividade(vagas=1)
        lotada.inscrever(object())
        evento.adicionar_atividade(lotada)
        evento.adicionar_atividade(disponivel)

        self.assertEqual(evento.listar_atividades_disponiveis(), [disponivel])


class SubmissaoTest(unittest.TestCase):
    def test_recebe_trabalho_dentro_do_prazo(self):
        evento = criar_evento()
        trabalho = object()

        evento.receber_submissao(trabalho)

        self.assertEqual(evento.trabalhos, [trabalho])

    def test_recusa_trabalho_apos_o_prazo(self):
        evento = criar_evento(prazo_submissao=HOJE - timedelta(days=1))

        with self.assertRaises(ValueError):
            evento.receber_submissao(object())

    def test_recusa_trabalho_duplicado(self):
        evento = criar_evento()
        trabalho = object()
        evento.receber_submissao(trabalho)

        with self.assertRaises(ValueError):
            evento.receber_submissao(trabalho)


if __name__ == "__main__":
    unittest.main()
