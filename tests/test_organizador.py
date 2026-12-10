import unittest
from datetime import date, datetime

from dominio.atividade import Palestra
from dominio.participante import Organizador, Participante


class TestOrganizador(unittest.TestCase):
    def setUp(self):
        self.organizador = Organizador()
        Participante(1, "Olga", "olga@example.com", "000", self.organizador)

    def criar_evento(self):
        return self.organizador.criar_evento(
            "SGEA", "2027", date(2027, 5, 1), date(2027, 5, 5), date(2027, 4, 1)
        )

    def test_criar_evento(self):
        evento = self.criar_evento()
        self.assertEqual(evento.edicao, "2027")

    def test_criar_evento_com_datas_invalidas(self):
        with self.assertRaises(ValueError):
            self.organizador.criar_evento(
                "SGEA", "2027", date(2027, 5, 5), date(2027, 5, 1), date(2027, 4, 1)
            )

    def test_adicionar_atividade(self):
        evento = self.criar_evento()
        palestra = Palestra(1, "POO", datetime(2027, 5, 2, 9), 2, 10, "Ana", "A1")
        self.organizador.adicionar_atividade(evento, palestra)
        self.assertEqual(evento.atividades, [palestra])

    def test_organizador_nao_emite_certificados(self):
        self.assertEqual(self.organizador.emitir_certificados(), [])


if __name__ == "__main__":
    unittest.main()
