import unittest
from datetime import datetime

from dominio.certificado import (
    CertificadoAvaliacao,
    CertificadoParticipacao,
    CertificadoTrabalho,
)
from dominio.participante import Papel, Participante


class PapelFalso(Papel):
    def __init__(self, tipo, certificados=()):
        self.tipo = tipo
        self.certificados = list(certificados)

    def obter_tipo_participacao(self):
        return self.tipo

    def emitir_certificados(self):
        return self.certificados


EMITIDO_EM = datetime(2026, 12, 5, 14, 30)


def criar_participante(nome="Ana", papel=None):
    return Participante(
        1, nome, "ana@example.com", "000", papel or PapelFalso("Ouvinte")
    )


class PapelTest(unittest.TestCase):
    def test_participante_comeca_com_o_papel_obrigatorio(self):
        papel = PapelFalso("Autor")

        self.assertEqual(criar_participante(papel=papel).papeis, [papel])

    def test_recusa_segundo_papel_do_mesmo_tipo(self):
        participante = criar_participante(papel=PapelFalso("Autor"))

        with self.assertRaises(ValueError):
            participante.adicionar_papel(PapelFalso("Autor"))

    def test_aceita_papel_de_outro_tipo(self):
        participante = criar_participante(papel=PapelFalso("Autor"))

        participante.adicionar_papel(PapelFalso("Avaliador"))

        self.assertEqual(len(participante.papeis), 2)


class CertificadoTest(unittest.TestCase):
    def test_subclasses_inicializam_atributos_comuns_e_proprios(self):
        participante = criar_participante()
        casos = [
            (CertificadoTrabalho, "titulo_trabalho", "Paper"),
            (CertificadoParticipacao, "carga_horaria", 4),
            (CertificadoAvaliacao, "titulo_trabalho_avaliado", "Paper"),
        ]

        for classe, atributo, valor in casos:
            with self.subTest(classe.__name__):
                certificado = classe("codigo", EMITIDO_EM, participante, valor)

                self.assertEqual(certificado.codigo_validacao, "codigo")
                self.assertEqual(certificado.data_emissao, EMITIDO_EM)
                self.assertIs(certificado.participante, participante)
                self.assertEqual(getattr(certificado, atributo), valor)

    def test_texto_gerado_contem_os_dados_do_certificado(self):
        participante = criar_participante()
        casos = [
            (CertificadoTrabalho, "Paper", "Trabalho: Paper"),
            (CertificadoParticipacao, 4, "Carga horária: 4h"),
            (CertificadoAvaliacao, "Paper", "Trabalho avaliado: Paper"),
        ]

        for classe, valor, linha_esperada in casos:
            with self.subTest(classe.__name__):
                texto = classe("codigo", EMITIDO_EM, participante, valor).gerar_texto()

                self.assertIn("Ana", texto)
                self.assertIn(linha_esperada, texto)
                self.assertIn("codigo", texto)
                self.assertIn("05/12/2026 14:30", texto)

    def test_novo_certificado_fica_ligado_ao_participante(self):
        participante = criar_participante()

        certificado = CertificadoParticipacao("codigo", EMITIDO_EM, participante, 4)

        self.assertEqual(participante.certificados, [certificado])

    def test_participante_pode_receber_varios_certificados(self):
        participante = criar_participante()

        primeiro = CertificadoParticipacao("primeiro", EMITIDO_EM, participante, 4)
        segundo = CertificadoTrabalho("segundo", EMITIDO_EM, participante, "Paper")

        self.assertEqual(participante.certificados, [primeiro, segundo])

    def test_recusa_certificado_de_outro_participante(self):
        certificado = CertificadoParticipacao(
            "codigo", EMITIDO_EM, criar_participante("Ana"), 4
        )
        outro = criar_participante("Bia")

        with self.assertRaises(ValueError):
            outro.adicionar_certificado(certificado)
        self.assertEqual(outro.certificados, [])

    def test_ignora_certificado_adicionado_duas_vezes(self):
        participante = criar_participante()
        certificado = CertificadoParticipacao("codigo", EMITIDO_EM, participante, 4)

        participante.adicionar_certificado(certificado)

        self.assertEqual(participante.certificados, [certificado])

    def test_emissao_reune_uma_vez_os_certificados_de_cada_papel(self):
        papel = PapelFalso("Autor")
        participante = criar_participante(papel=papel)
        recebido = CertificadoParticipacao("recebido", EMITIDO_EM, participante, 4)
        do_papel = CertificadoTrabalho("do-papel", EMITIDO_EM, participante, "Paper")
        papel.certificados = [do_papel]

        participante.emitir_certificados()

        self.assertEqual(participante.emitir_certificados(), [recebido, do_papel])


if __name__ == "__main__":
    unittest.main()
