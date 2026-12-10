import unittest
from datetime import datetime

from dominio.atividade import Palestra
from dominio.inscricao import Inscricao
from dominio.participante import Autor, Avaliador, Organizador, Ouvinte, Participante
from dominio.trabalho_academico import AreaTematica, StatusTrabalho, TrabalhoAcademico


def criar_trabalho(status=StatusTrabalho.SUBMETIDO):
    return TrabalhoAcademico(1, "POO", "Resumo", AreaTematica.BANCO_DE_DADOS, status)


class TestHistorico(unittest.TestCase):
    def test_papel_conhece_participante(self):
        ouvinte = Ouvinte("IF")
        participante = Participante(1, "Ana", "a@x", "1", ouvinte)
        self.assertIs(ouvinte.participante, participante)

    def test_autor_registra_trabalho_aprovado_e_recebe_certificado(self):
        autor = Autor("0000")
        Participante(1, "Ana", "a@x", "1", autor)
        trabalho = criar_trabalho(StatusTrabalho.APROVADO)
        autor.registrar_trabalho(trabalho)
        autor.registrar_trabalho(trabalho)
        self.assertEqual(autor.trabalhos, [trabalho])
        self.assertEqual(trabalho.autores, [autor])
        self.assertEqual(len(autor.emitir_certificados()), 1)

    def test_avaliador_registra_trabalho_avaliado_e_recebe_certificado(self):
        avaliador = Avaliador(AreaTematica.BANCO_DE_DADOS, "Dr")
        Participante(1, "Bia", "b@x", "1", avaliador)
        avaliador.registrar_trabalho_avaliado(criar_trabalho(StatusTrabalho.REPROVADO))
        self.assertEqual(len(avaliador.emitir_certificados()), 1)

    def test_mesma_pessoa_nao_avalia_trabalho_proprio_em_outro_papel(self):
        autor = Autor("0000")
        pessoa = Participante(1, "Ana", "a@x", "1", autor)
        trabalho = criar_trabalho()
        autor.registrar_trabalho(trabalho)
        avaliador_mesma_pessoa = Avaliador(AreaTematica.BANCO_DE_DADOS, "Dr")
        Participante(pessoa.id, pessoa.nome, pessoa.email, pessoa.cpf, avaliador_mesma_pessoa)
        with self.assertRaises(ValueError):
            trabalho.atribuir_avaliador(avaliador_mesma_pessoa)

    def test_organizador_registra_presenca_e_ouvinte_recebe_certificado(self):
        ouvinte = Ouvinte("IF")
        Participante(2, "Caio", "c@x", "2", ouvinte)
        palestra = Palestra(1, "POO", datetime(2026, 12, 11, 9), 2, 10, "P", "A")
        inscricao = palestra.inscrever(ouvinte)
        self.assertEqual(ouvinte.emitir_certificados(), [])
        Organizador().registrar_presenca(inscricao)
        certificados = ouvinte.emitir_certificados()
        self.assertEqual(certificados[0].carga_horaria, 2)


if __name__ == "__main__":
    unittest.main()
