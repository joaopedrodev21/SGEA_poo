from datetime import date, datetime
from typing import List, Optional

from dominio.atividade import Atividade, Minicurso, Oficina, Palestra
from dominio.evento import Evento
from dominio.inscricao import Inscricao
from dominio.participante import Autor, Avaliador, Ouvinte, Participante
from dominio.trabalho_academico import AreaTematica, StatusTrabalho, TrabalhoAcademico

from .database import obter_conexao


class RepositorioSGEA:
    """Repositório central para persistência e recuperação dos objetos de domínio."""

    def __init__(self, caminho_db=None):
        self.caminho_db = caminho_db

    def _conectar(self):
        return (
            obter_conexao(self.caminho_db)
            if self.caminho_db
            else obter_conexao()
        )

    # EVENTO
    def salvar_evento(self, evento: Evento) -> int:
        with self._conectar() as conn:
            cursor = conn.execute(
                """
                INSERT INTO eventos (nome, edicao, data_inicio, data_fim, prazo_submissao)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(edicao) DO UPDATE SET
                    nome=excluded.nome,
                    data_inicio=excluded.data_inicio,
                    data_fim=excluded.data_fim,
                    prazo_submissao=excluded.prazo_submissao
            """,
                (
                    evento.nome,
                    evento.edicao,
                    evento.data_inicio.isoformat(),
                    evento.data_fim.isoformat(),
                    evento.prazo_submissao.isoformat(),
                ),
            )
            return cursor.lastrowid

    def obter_evento_por_edicao(self, edicao: str) -> Optional[Evento]:
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT * FROM eventos WHERE edicao = ?", (edicao,)
            ).fetchone()
            if not linha:
                return None
            return Evento(
                nome=linha["nome"],
                edicao=linha["edicao"],
                data_inicio=date.fromisoformat(linha["data_inicio"]),
                data_fim=date.fromisoformat(linha["data_fim"]),
                prazo_submissao=date.fromisoformat(linha["prazo_submissao"]),
            )

    # ATIVIDADES
    def salvar_atividade(self, atividade: Atividade, evento_id: int) -> None:
        tipo = atividade.__class__.__name__
        dados_extras = {
            "palestrante": getattr(atividade, "palestrante", None),
            "auditorio": getattr(atividade, "auditorio", None),
            "facilitador": getattr(atividade, "facilitador", None),
            "material_necessario": getattr(
                atividade, "material_necessario", None
            ),
            "instrutor": getattr(atividade, "instrutor", None),
            "laboratorio": getattr(atividade, "laboratorio", None),
            "exige_notebook": int(getattr(atividade, "exige_notebook", 0)),
        }

        with self._conectar() as conn:
            conn.execute(
                """
                INSERT INTO atividades (
                    codigo, evento_id, titulo, data_hora, carga_horaria, vagas_totais,
                    tipo_atividade, palestrante, auditorio, facilitador,
                    material_necessario, instrutor, laboratorio, exige_notebook
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(codigo) DO UPDATE SET
                    titulo=excluded.titulo,
                    data_hora=excluded.data_hora,
                    carga_horaria=excluded.carga_horaria,
                    vagas_totais=excluded.vagas_totais
            """,
                (
                    atividade.codigo,
                    evento_id,
                    atividade.titulo,
                    atividade.data_hora.isoformat(),
                    atividade.carga_horaria,
                    atividade.vagas_totais,
                    tipo,
                    dados_extras["palestrante"],
                    dados_extras["auditorio"],
                    dados_extras["facilitador"],
                    dados_extras["material_necessario"],
                    dados_extras["instrutor"],
                    dados_extras["laboratorio"],
                    dados_extras["exige_notebook"],
                ),
            )

    def listar_atividades(self) -> List[Atividade]:
        with self._conectar() as conn:
            linhas = conn.execute("SELECT * FROM atividades").fetchall()
            atividades = []
            for row in linhas:
                d_hora = datetime.fromisoformat(row["data_hora"])
                tipo = row["tipo_atividade"]

                if tipo == "Palestra":
                    atv = Palestra(
                        row["codigo"],
                        row["titulo"],
                        d_hora,
                        row["carga_horaria"],
                        row["vagas_totais"],
                        row["palestrante"],
                        row["auditorio"],
                    )
                elif tipo == "Oficina":
                    atv = Oficina(
                        row["codigo"],
                        row["titulo"],
                        d_hora,
                        row["carga_horaria"],
                        row["vagas_totais"],
                        row["facilitador"],
                        row["material_necessario"],
                    )
                elif tipo == "Minicurso":
                    atv = Minicurso(
                        row["codigo"],
                        row["titulo"],
                        d_hora,
                        row["carga_horaria"],
                        row["vagas_totais"],
                        row["instrutor"],
                        row["laboratorio"],
                        bool(row["exige_notebook"]),
                    )
                atividades.append(atv)
            return atividades

    # PARTICIPANTE E INSCRIÇÃO
    def salvar_participante(self, participante: Participante) -> None:
        with self._conectar() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO participantes (id, nome, email, cpf)
                VALUES (?, ?, ?, ?)
            """,
                (
                    participante.id,
                    participante.nome,
                    participante.email,
                    participante.cpf,
                ),
            )

            # Salvar papéis
            for papel in participante.papeis:
                tipo = papel.obter_tipo_participacao()
                inst = getattr(papel, "instituicao", None)
                notebook = int(getattr(papel, "possui_notebook", 1))
                orcid = getattr(papel, "orcid", None)
                titulacao = getattr(papel, "titulacao", None)
                esp = getattr(papel, "area_especialidade", None)
                area_esp_val = esp.value if esp else None

                conn.execute(
                    """
                    INSERT INTO papeis (
                        participante_id, tipo_papel, instituicao, possui_notebook,
                        area_especialidade, titulacao, orcid
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(participante_id, tipo_papel) DO UPDATE SET
                        instituicao=excluded.instituicao,
                        possui_notebook=excluded.possui_notebook,
                        area_especialidade=excluded.area_especialidade,
                        titulacao=excluded.titulacao,
                        orcid=excluded.orcid
                """,
                    (
                        participante.id,
                        tipo,
                        inst,
                        notebook,
                        area_esp_val,
                        titulacao,
                        orcid,
                    ),
                )

    def salvar_inscricao(
        self, participante_id: int, atividade_codigo: int, presente: bool = False
    ) -> None:
        with self._conectar() as conn:
            conn.execute(
                """
                INSERT INTO inscricoes (ouvinte_participante_id, atividade_codigo, data_inscricao, presente)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(ouvinte_participante_id, atividade_codigo) DO UPDATE SET
                    presente=excluded.presente
            """,
                (
                    participante_id,
                    atividade_codigo,
                    datetime.now().isoformat(),
                    int(presente),
                ),
            )

    # TRABALHO ACADÊMICO
    def salvar_trabalho(
        self, trabalho: TrabalhoAcademico, evento_id: int, autor_id: int
    ) -> None:
        with self._conectar() as conn:
            conn.execute(
                """
                INSERT INTO trabalhos_academicos (
                    id, evento_id, titulo, resumo, area_tematica, status, nota_final, parecer, avaliador_participante_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    status=excluded.status,
                    nota_final=excluded.nota_final,
                    parecer=excluded.parecer,
                    avaliador_participante_id=excluded.avaliador_participante_id
            """,
                (
                    trabalho.id,
                    evento_id,
                    trabalho.titulo,
                    trabalho.resumo,
                    trabalho.area_tematica.value,
                    trabalho.status.value,
                    trabalho.nota_final,
                    trabalho.parecer,
                    None,
                ),
            )
            # Vincular autor
            conn.execute(
                """
                INSERT OR IGNORE INTO trabalho_autores (trabalho_id, autor_participante_id)
                VALUES (?, ?)
            """,
                (trabalho.id, autor_id),
            )
