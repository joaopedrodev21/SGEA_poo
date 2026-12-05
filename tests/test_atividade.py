import unittest
from datetime import datetime

from dominio.atividade import Minicurso, Oficina, Palestra
from dominio.inscricao import Inscricao

DATA_HORA = datetime(2026, 12, 10, 14, 0)


def criar_atividade(vagas=2):
    return Palestra(1, "POO", DATA_HORA, 2, vagas, "Ana", "A1")


class InicializacaoTest(unittest.TestCase):
    def test_subclasses_inicializam_atributos_comuns_e_proprios(self):
        casos = [
            (Palestra, ("Ana", "A1"), {"palestrante": "Ana", "auditorio": "A1"}),
            (
                Oficina,
                ("Bia", "Papel"),
                {"facilitador": "Bia", "material_necessario": "Papel"},
            ),
            (
                Minicurso,
                ("Caio", "Lab 1", True),
                {"instrutor": "Caio", "laboratorio": "Lab 1", "exige_notebook": True},
            ),
        ]

        for classe, extras, esperado in casos:
            with self.subTest(classe.__name__):
                atividade = classe(1, "POO", DATA_HORA, 4, 30, *extras)

                self.assertEqual(atividade.codigo, 1)
                self.assertEqual(atividade.titulo, "POO")
                self.assertEqual(atividade.data_hora, DATA_HORA)
                self.assertEqual(atividade.carga_horaria, 4)
                self.assertEqual(atividade.vagas_totais, 30)
                for atributo, valor in esperado.items():
                    self.assertEqual(getattr(atividade, atributo), valor)


class InscricaoEmAtividadeTest(unittest.TestCase):
    def test_inscricao_ocupa_uma_vaga(self):
        atividade = criar_atividade(vagas=2)

        atividade.inscrever(object())

        self.assertEqual(atividade.vagas_disponiveis(), 1)

    def test_inscricao_liga_ouvinte_e_atividade(self):
        atividade = criar_atividade()
        ouvinte = object()

        inscricao = atividade.inscrever(ouvinte)

        self.assertIsInstance(inscricao, Inscricao)
        self.assertIs(inscricao.ouvinte, ouvinte)
        self.assertIs(inscricao.atividade, atividade)
        self.assertEqual(atividade.inscricoes, [inscricao])

    def test_recusa_o_mesmo_ouvinte_duas_vezes(self):
        atividade = criar_atividade()
        ouvinte = object()
        atividade.inscrever(ouvinte)

        with self.assertRaises(ValueError):
            atividade.inscrever(ouvinte)

    def test_recusa_inscricao_sem_vagas(self):
        atividade = criar_atividade(vagas=1)
        atividade.inscrever(object())

        with self.assertRaises(ValueError):
            atividade.inscrever(object())

    def test_alterar_a_lista_retornada_nao_altera_a_atividade(self):
        atividade = criar_atividade()
        atividade.inscrever(object())

        atividade.inscricoes.clear()

        self.assertEqual(len(atividade.inscricoes), 1)


if __name__ == "__main__":
    unittest.main()
