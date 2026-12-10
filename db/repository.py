from datetime import date, datetime
from typing import List, Optional, Tuple

from dominio.atividade import Atividade, Minicurso, Oficina, Palestra
from dominio.certificado import (
    Certificado,
    CertificadoAvaliacao,
    CertificadoParticipacao,
    CertificadoTrabalho,
)
from dominio.evento import Evento
from dominio.inscricao import Inscricao
from dominio.participante import (
    Autor,
    Avaliador,
    Ouvinte,
    Papel,
    Participante,
)
from dominio.trabalho_academico import (
    AreaTematica,
    StatusTrabalho,
    TrabalhoAcademico,
)

from .database import obter_conexao


class RepositorioSGEA:
    """Repositório central para persistência e recuperação dos objetos de domínio."""

    def __init__(self, caminho_db=None):
        """Usa o banco informado ou, sem argumento, o banco padrão do projeto."""
        self.caminho_db = caminho_db

    def _conectar(self):
        """Abre uma conexão com o banco configurado."""
        return (
            obter_conexao(self.caminho_db)
            if self.caminho_db
            else obter_conexao()
        )

    # =========================================================================
    # EVENTO
    # =========================================================================
    def salvar_evento(self, evento: Evento) -> int:
        """Insere o evento ou atualiza o de mesma edição; o id retornado só é confiável na inserção."""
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

    def obter_id_evento_por_edicao(self, edicao: str) -> Optional[int]:
        """Retorna o id do evento da edição, ou None se não existir."""
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT id FROM eventos WHERE edicao = ?", (edicao,)
            ).fetchone()
            return linha["id"] if linha else None

    # =========================================================================
    # ATIVIDADES
    # =========================================================================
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

    # =========================================================================
    # PARTICIPANTE E PAPEIS
    # =========================================================================
    def _instanciar_papel_da_linha(self, linha) -> Optional[Papel]:
        """Monta o papel certo a partir de uma linha da tabela papeis, ou None para um tipo desconhecido."""
        tipo = linha["tipo_papel"]
        if tipo == "Ouvinte":
            papel = Ouvinte(
                instituicao=linha["instituicao"] or "",
                possui_notebook=bool(linha["possui_notebook"]),
            )
        elif tipo == "Avaliador":
            area_str = linha["area_especialidade"]
            papel = Avaliador(
                area_especialidade=AreaTematica[area_str] if area_str else AreaTematica.DESENVOLVIMENTO_WEB,
                titulacao=linha["titulacao"] or "",
            )
        elif tipo == "Autor":
            papel = Autor(orcid=linha["orcid"] or "")
        else:
            return None
        return papel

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

    def obter_participante_por_id(self, participante_id: int) -> Optional[Participante]:
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT * FROM participantes WHERE id = ?", (participante_id,)
            ).fetchone()
            if not linha:
                return None

            papeis: list[Papel] = []
            papel_linhas = conn.execute(
                "SELECT * FROM papeis WHERE participante_id = ?", (participante_id,)
            ).fetchall()

            for pl in papel_linhas:
                papel = self._instanciar_papel_da_linha(pl)
                if papel:
                    papeis.append(papel)

            if not papeis:
                return None

            participante = Participante(
                id=linha["id"],
                nome=linha["nome"],
                email=linha["email"],
                cpf=linha["cpf"],
                papel=papeis[0],
            )
            for p in papeis[1:]:
                participante.adicionar_papel(p)

            return participante

    def salvar_inscricao(
        self, participante_id: int, atividade_codigo: int, presente: bool = False
    ) -> None:
        """Salva a inscrição; se ela já existe, atualiza só a presença."""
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

    # =========================================================================
    # TRABALHO ACADÊMICO
    # =========================================================================
    def salvar_trabalho(
        self,
        trabalho: TrabalhoAcademico,
        evento_id: int,
        autor_id: int,
        avaliador_id: Optional[int] = None,
    ) -> None:
        """Insere o trabalho no evento (se o id já existe, atualiza status, nota, parecer e avaliador) e o vincula ao autor."""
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
                    avaliador_id,
                ),
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO trabalho_autores (trabalho_id, autor_participante_id)
                VALUES (?, ?)
            """,
                (trabalho.id, autor_id),
            )

    def obter_trabalho_por_id(self, trabalho_id: int) -> Optional[TrabalhoAcademico]:
        """Busca o trabalho já com os seus autores, ou None se não existir."""
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT * FROM trabalhos_academicos WHERE id = ?", (trabalho_id,)
            ).fetchone()
            if not linha:
                return None
            return TrabalhoAcademico(
                id=linha["id"],
                titulo=linha["titulo"],
                resumo=linha["resumo"],
                area_tematica=AreaTematica[linha["area_tematica"]],
                status=StatusTrabalho[linha["status"]],
                nota_final=linha["nota_final"],
                parecer=linha["parecer"] or "",
            )

    def listar_trabalhos_pendentes(self) -> List[TrabalhoAcademico]:
        """Retorna trabalhos com status SUBMETIDO (aguardando avaliação)."""
        with self._conectar() as conn:
            linhas = conn.execute(
                "SELECT * FROM trabalhos_academicos WHERE status = ?",
                (StatusTrabalho.SUBMETIDO.value,),
            ).fetchall()
            return [
                TrabalhoAcademico(
                    id=l["id"],
                    titulo=l["titulo"],
                    resumo=l["resumo"],
                    area_tematica=AreaTematica[l["area_tematica"]],
                    status=StatusTrabalho[l["status"]],
                    nota_final=l["nota_final"],
                    parecer=l["parecer"] or "",
                )
                for l in linhas
            ]

    # =========================================================================
    # CERTIFICADO
    # =========================================================================
    def salvar_certificado(self, certificado: Certificado) -> None:
        """Salva o certificado na primeira emissão; se o código já existe, mantém a data original."""
        with self._conectar() as conn:
            nome_classe = certificado.__class__.__name__
            tipo = nome_classe.replace("Certificado", "")
            carga = getattr(certificado, "carga_horaria", None)
            titulo = (
                getattr(certificado, "titulo_trabalho", None)
                or getattr(certificado, "titulo_trabalho_avaliado", None)
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO certificados (
                    codigo_validacao, participante_id, data_emissao, tipo_certificado,
                    carga_horaria, titulo_trabalho, titulo_trabalho_avaliado
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    certificado.codigo_validacao,
                    certificado.participante.id,
                    certificado.data_emissao.isoformat(),
                    tipo,
                    carga,
                    titulo,
                    None,
                ),
            )

    def obter_certificado_por_codigo(
        self, codigo_validacao: str
    ) -> Optional[Certificado]:
        """Busca o certificado pelo código de validação, ou None se não existir."""
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT * FROM certificados WHERE codigo_validacao = ?",
                (codigo_validacao,),
            ).fetchone()
            if not linha:
                return None

            participante = self.obter_participante_por_id(linha["participante_id"])
            if not participante:
                return None

            tipo = linha["tipo_certificado"]
            data = datetime.fromisoformat(linha["data_emissao"])

            if tipo == "Participacao":
                return CertificadoParticipacao(
                    codigo_validacao=linha["codigo_validacao"],
                    data_emissao=data,
                    participante=participante,
                    carga_horaria=linha["carga_horaria"],
                )
            if tipo == "Trabalho":
                return CertificadoTrabalho(
                    codigo_validacao=linha["codigo_validacao"],
                    data_emissao=data,
                    participante=participante,
                    titulo_trabalho=linha["titulo_trabalho"],
                )
            if tipo == "Avaliacao":
                return CertificadoAvaliacao(
                    codigo_validacao=linha["codigo_validacao"],
                    data_emissao=data,
                    participante=participante,
                    titulo_trabalho_avaliado=linha["titulo_trabalho_avaliado"],
                )
            return None
