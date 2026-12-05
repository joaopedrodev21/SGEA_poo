import unittest

from dominio.participante import Papel, Participante


class StubRole(Papel):
    def __init__(self, kind, certificates=()):
        self.kind = kind
        self.certificates = list(certificates)

    def obter_tipo_participacao(self):
        return self.kind

    def emitir_certificados(self):
        return self.certificates


def make_participant(name="Ana", role=None):
    return Participante(1, name, "ana@example.com", "000", role or StubRole("Ouvinte"))


class RoleTest(unittest.TestCase):
    def test_participant_starts_with_the_required_role(self):
        role = StubRole("Autor")

        self.assertEqual(make_participant(role=role).papeis, [role])

    def test_rejects_a_second_role_of_the_same_type(self):
        participant = make_participant(role=StubRole("Autor"))

        with self.assertRaises(ValueError):
            participant.adicionar_papel(StubRole("Autor"))

    def test_accepts_a_role_of_another_type(self):
        participant = make_participant(role=StubRole("Autor"))

        participant.adicionar_papel(StubRole("Avaliador"))

        self.assertEqual(len(participant.papeis), 2)


if __name__ == "__main__":
    unittest.main()
