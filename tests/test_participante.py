import unittest
from datetime import datetime

from dominio.certificado import (
    CertificadoAvaliacao,
    CertificadoParticipacao,
    CertificadoTrabalho,
)
from dominio.participante import Papel, Participante


class StubRole(Papel):
    def __init__(self, kind, certificates=()):
        self.kind = kind
        self.certificates = list(certificates)

    def obter_tipo_participacao(self):
        return self.kind

    def emitir_certificados(self):
        return self.certificates


ISSUED_AT = datetime(2026, 12, 5, 14, 30)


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


class CertificateTest(unittest.TestCase):
    def test_subclasses_initialize_common_and_own_attributes(self):
        participant = make_participant()
        cases = [
            (CertificadoTrabalho, "titulo_trabalho", "Paper"),
            (CertificadoParticipacao, "carga_horaria", 4),
            (CertificadoAvaliacao, "titulo_trabalho_avaliado", "Paper"),
        ]

        for certificate_class, attribute, value in cases:
            with self.subTest(certificate_class.__name__):
                certificate = certificate_class("code", ISSUED_AT, participant, value)

                self.assertEqual(certificate.codigo_validacao, "code")
                self.assertEqual(certificate.data_emissao, ISSUED_AT)
                self.assertIs(certificate.participante, participant)
                self.assertEqual(getattr(certificate, attribute), value)

    def test_generated_text_contains_the_certificate_data(self):
        participant = make_participant()
        cases = [
            (CertificadoTrabalho, "Paper", "Trabalho: Paper"),
            (CertificadoParticipacao, 4, "Carga horária: 4h"),
            (CertificadoAvaliacao, "Paper", "Trabalho avaliado: Paper"),
        ]

        for certificate_class, value, expected_line in cases:
            with self.subTest(certificate_class.__name__):
                text = certificate_class(
                    "code", ISSUED_AT, participant, value
                ).gerar_texto()

                self.assertIn("Ana", text)
                self.assertIn(expected_line, text)
                self.assertIn("code", text)
                self.assertIn("05/12/2026 14:30", text)

    def test_new_certificate_is_linked_to_its_participant(self):
        participant = make_participant()

        certificate = CertificadoParticipacao("code", ISSUED_AT, participant, 4)

        self.assertEqual(participant.certificados, [certificate])

    def test_participant_can_receive_several_certificates(self):
        participant = make_participant()

        first = CertificadoParticipacao("first", ISSUED_AT, participant, 4)
        second = CertificadoTrabalho("second", ISSUED_AT, participant, "Paper")

        self.assertEqual(participant.certificados, [first, second])

    def test_rejects_a_certificate_of_another_participant(self):
        certificate = CertificadoParticipacao(
            "code", ISSUED_AT, make_participant("Ana"), 4
        )
        other = make_participant("Bia")

        with self.assertRaises(ValueError):
            other.adicionar_certificado(certificate)
        self.assertEqual(other.certificados, [])

    def test_ignores_a_certificate_added_twice(self):
        participant = make_participant()
        certificate = CertificadoParticipacao("code", ISSUED_AT, participant, 4)

        participant.adicionar_certificado(certificate)

        self.assertEqual(participant.certificados, [certificate])

    def test_issuing_collects_the_certificates_of_every_role_once(self):
        role = StubRole("Autor")
        participant = make_participant(role=role)
        received = CertificadoParticipacao("received", ISSUED_AT, participant, 4)
        from_role = CertificadoTrabalho("from-role", ISSUED_AT, participant, "Paper")
        role.certificates = [from_role]

        participant.emitir_certificados()

        self.assertEqual(participant.emitir_certificados(), [received, from_role])


if __name__ == "__main__":
    unittest.main()
