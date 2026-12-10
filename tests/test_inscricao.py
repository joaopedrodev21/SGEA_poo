import unittest
from datetime import datetime

from dominio.inscricao import Inscricao


def criar_inscricao():
    return Inscricao(object(), object(), datetime(2026, 12, 5))


class FrequenciaTest(unittest.TestCase):
    def test_inscricao_nova_nao_tem_presenca(self):
        inscricao = criar_inscricao()

        self.assertFalse(inscricao.presente)
        self.assertFalse(inscricao.validar_frequencia())

    def test_registrar_presenca_valida_a_frequencia(self):
        inscricao = criar_inscricao()

        inscricao.registrar_presenca()

        self.assertTrue(inscricao.validar_frequencia())

    def test_cancelar_presenca_tira_o_direito_ao_certificado(self):
        inscricao = criar_inscricao()
        inscricao.registrar_presenca()

        inscricao.cancelar_presenca()

        self.assertFalse(inscricao.validar_frequencia())


if __name__ == "__main__":
    unittest.main()
