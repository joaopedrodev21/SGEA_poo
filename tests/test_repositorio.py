import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from db import RepositorioSGEA, inicializar_banco
from dominio.certificado import CertificadoParticipacao
from dominio.participante import Ouvinte, Participante


class RepositorioTest(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        caminho = Path(self.pasta.name) / "teste.db"
        inicializar_banco(caminho)
        self.repo = RepositorioSGEA(caminho)
        self.ana = Participante(
            self.repo.proximo_id_participante(), "Ana", "ana@x.com", "111.111.111-11", Ouvinte("IFRN")
        )
        self.repo.salvar_participante(self.ana, senha="segredo1")

    def tearDown(self):
        self.pasta.cleanup()

    def test_autentica_com_a_senha_certa(self):
        self.assertEqual(self.repo.autenticar("ANA@x.com", "segredo1").id, self.ana.id)
        self.assertIsNone(self.repo.autenticar("ana@x.com", "errada"))

    def test_cadastro_com_email_repetido_nao_sobrescreve_ninguem(self):
        intrusa = Participante(
            self.repo.proximo_id_participante(), "Bia", "ana@x.com", "222.222.222-22", Ouvinte("UFRN")
        )

        with self.assertRaises(ValueError):
            self.repo.salvar_participante(intrusa, senha="outra123")
        self.assertEqual(self.repo.autenticar("ana@x.com", "segredo1").nome, "Ana")

    def test_proximo_id_nao_reutiliza_um_existente(self):
        self.assertEqual(self.repo.proximo_id_participante(), self.ana.id + 1)

    def test_certificado_mantem_a_data_da_primeira_emissao(self):
        primeira = datetime(2026, 12, 1, 10, 0)
        for data in (primeira, datetime(2026, 12, 9, 18, 0)):
            self.repo.salvar_certificado(
                CertificadoParticipacao("CERT-1", data, self.ana, carga_horaria=2)
            )

        self.assertEqual(self.repo.obter_certificado_por_codigo("CERT-1").data_emissao, primeira)


if __name__ == "__main__":
    unittest.main()
