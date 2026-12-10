import re
import sqlite3
from datetime import date, datetime
from typing import List, Optional

from werkzeug.security import check_password_hash, generate_password_hash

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
    Organizador,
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

    def _proximo_id(self, tabela: str, coluna: str) -> int:
        """Retorna o maior valor da coluna mais um; tabela e coluna vêm só do próprio repositório."""
        with self._conectar() as conn:
            linha = conn.execute(f"SELECT COALESCE(MAX({coluna}), 0) + 1 AS proximo FROM {tabela}").fetchone()
            return linha["proximo"]

    def proximo_id_participante(self) -> int:
        """Próximo id livre para um participante."""
        return self._proximo_id("participantes", "id")

    def proximo_id_trabalho(self) -> int:
        """Próximo id livre para um trabalho acadêmico."""
        return self._proximo_id("trabalhos_academicos", "id")

    def proximo_codigo_atividade(self) -> int:
        """Próximo código livre para uma atividade."""
        return self._proximo_id("atividades", "codigo")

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

    def obter_evento_por_edicao(
        self, edicao: str, com_atividades: bool = False
    ) -> Optional[Evento]:
        """Busca o evento pela edição, opcionalmente já com a programação."""
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT * FROM eventos WHERE edicao = ?", (edicao,)
            ).fetchone()
        if not linha:
            return None
        evento = self._evento_da_linha(linha)
        if com_atividades:
            for atividade in self.listar_atividades(linha["id"]):
                evento.adicionar_atividade(atividade)
        return evento

    def listar_eventos(self) -> List[Evento]:
        """Retorna todos os eventos, do mais antigo ao mais recente."""
        with self._conectar() as conn:
            linhas = conn.execute(
                "SELECT * FROM eventos ORDER BY data_inicio"
            ).fetchall()
            return [self._evento_da_linha(linha) for linha in linhas]

    def _evento_da_linha(self, linha) -> Evento:
        """Monta um Evento a partir de uma linha da tabela eventos."""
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
        """Insere a atividade no evento; se o código já existe, atualiza só título, horário, carga horária e vagas."""
        tipo = atividade.obter_tipo()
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

    def _atividade_da_linha(self, row) -> Atividade:
        """Monta a subclasse certa de Atividade a partir de uma linha da tabela."""
        d_hora = datetime.fromisoformat(row["data_hora"])
        tipo = row["tipo_atividade"]
        if tipo == "Oficina":
            return Oficina(
                row["codigo"],
                row["titulo"],
                d_hora,
                row["carga_horaria"],
                row["vagas_totais"],
                row["facilitador"],
                row["material_necessario"],
            )
        if tipo == "Minicurso":
            return Minicurso(
                row["codigo"],
                row["titulo"],
                d_hora,
                row["carga_horaria"],
                row["vagas_totais"],
                row["instrutor"],
                row["laboratorio"],
                bool(row["exige_notebook"]),
            )
        return Palestra(
            row["codigo"],
            row["titulo"],
            d_hora,
            row["carga_horaria"],
            row["vagas_totais"],
            row["palestrante"],
            row["auditorio"],
        )

    def listar_atividades(self, evento_id: Optional[int] = None) -> List[Atividade]:
        """Retorna as atividades, de um evento ou de todos, já com as inscrições."""
        with self._conectar() as conn:
            if evento_id is None:
                linhas = conn.execute("SELECT * FROM atividades").fetchall()
            else:
                linhas = conn.execute(
                    "SELECT * FROM atividades WHERE evento_id = ?", (evento_id,)
                ).fetchall()
            atividades = [self._atividade_da_linha(row) for row in linhas]
            self._carregar_inscricoes(conn, atividades)
            return atividades

    def _carregar_inscricoes(self, conn, atividades: List[Atividade]) -> None:
        """Refaz nas atividades as inscrições salvas e a presença; a data de inscrição recarregada é a hora atual."""
        por_codigo = {atividade.codigo: atividade for atividade in atividades}
        ouvintes = {}
        linhas = conn.execute(
            "SELECT ouvinte_participante_id, atividade_codigo, presente FROM inscricoes ORDER BY data_inscricao"
        ).fetchall()
        for linha in linhas:
            atividade = por_codigo.get(linha["atividade_codigo"])
            if not atividade:
                continue
            participante_id = linha["ouvinte_participante_id"]
            if participante_id not in ouvintes:
                participante = self.obter_participante_por_id(
                    participante_id, carregar_historico=False
                )
                ouvintes[participante_id] = self._papel_do_tipo(participante, "Ouvinte")
            ouvinte = ouvintes[participante_id]
            if ouvinte:
                inscricao = atividade.inscrever(ouvinte)
                if linha["presente"]:
                    inscricao.registrar_presenca()

    def listar_codigos_inscritos(self, participante_id: int) -> set[int]:
        """Retorna os códigos das atividades em que o participante está inscrito."""
        with self._conectar() as conn:
            linhas = conn.execute(
                "SELECT atividade_codigo FROM inscricoes WHERE ouvinte_participante_id = ?",
                (participante_id,),
            ).fetchall()
            return {linha["atividade_codigo"] for linha in linhas}

    # =========================================================================
    # PARTICIPANTE E PAPEIS
    # =========================================================================
    @staticmethod
    def _papel_do_tipo(participante: Optional[Participante], tipo: str) -> Optional[Papel]:
        """Retorna o papel do tipo pedido, ou None se o participante não o tiver."""
        if not participante:
            return None
        return next(
            (p for p in participante.papeis if p.obter_tipo_participacao() == tipo),
            None,
        )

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
                area_especialidade=AreaTematica(area_str) if area_str else AreaTematica.DESENVOLVIMENTO_WEB,
                titulacao=linha["titulacao"] or "",
            )
        elif tipo == "Autor":
            papel = Autor(orcid=linha["orcid"] or "")
        elif tipo == "Organizador":
            papel = Organizador()
        else:
            return None
        return papel

    def salvar_participante(self, participante: Participante, senha: Optional[str] = None) -> None:
        """Insere ou atualiza o participante e os seus papéis; recusa e-mail ou CPF já usados por outra pessoa."""
        senha_hash = generate_password_hash(senha) if senha else None
        try:
            with self._conectar() as conn:
                conn.execute(
                    """
                    INSERT INTO participantes (id, nome, email, cpf, senha_hash)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        nome=excluded.nome,
                        email=excluded.email,
                        cpf=excluded.cpf,
                        senha_hash=COALESCE(excluded.senha_hash, participantes.senha_hash)
                """,
                    (
                        participante.id,
                        participante.nome,
                        participante.email,
                        participante.cpf,
                        senha_hash,
                    ),
                )
                self._salvar_papeis(conn, participante)
        except sqlite3.IntegrityError:
            raise ValueError("Já existe um participante com este e-mail ou CPF.") from None

    def autenticar(self, email: str, senha: str) -> Optional[Participante]:
        """Retorna o participante dono do e-mail se a senha conferir; contas antigas, sem senha, entram com o CPF."""
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT id, cpf, senha_hash FROM participantes WHERE lower(email) = lower(?)",
                (email.strip(),),
            ).fetchone()
        if not linha:
            return None
        if linha["senha_hash"]:
            confere = check_password_hash(linha["senha_hash"], senha)
        else:
            confere = re.sub(r"\D", "", senha) == re.sub(r"\D", "", linha["cpf"])
        return self.obter_participante_por_id(linha["id"]) if confere else None

    def _salvar_papeis(self, conn, participante: Participante) -> None:
        """Insere ou atualiza cada papel do participante."""

        for papel in participante.papeis:
            esp = getattr(papel, "area_especialidade", None)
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
                    papel.obter_tipo_participacao(),
                    getattr(papel, "instituicao", None),
                    int(getattr(papel, "possui_notebook", 1)),
                    esp.value if esp else None,
                    getattr(papel, "titulacao", None),
                    getattr(papel, "orcid", None),
                ),
            )

    def obter_participante_por_id(
        self, participante_id: int, carregar_historico: bool = True
    ) -> Optional[Participante]:
        """Busca o participante com os papéis e, por padrão, o histórico de cada papel; None se não existir ou não tiver papel."""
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

            if carregar_historico:
                self._carregar_historico(conn, participante)

            return participante

    def _carregar_historico(self, conn, participante: Participante) -> None:
        """Refaz no ouvinte as inscrições com presença, no autor os seus trabalhos e no avaliador os trabalhos que ele já avaliou."""
        ouvinte = self._papel_do_tipo(participante, "Ouvinte")
        if ouvinte:
            linhas = conn.execute(
                """
                SELECT a.*, i.data_inscricao, i.presente
                FROM inscricoes i JOIN atividades a ON a.codigo = i.atividade_codigo
                WHERE i.ouvinte_participante_id = ?
                ORDER BY a.data_hora
            """,
                (participante.id,),
            ).fetchall()
            for linha in linhas:
                inscricao = Inscricao(
                    ouvinte,
                    self._atividade_da_linha(linha),
                    datetime.fromisoformat(linha["data_inscricao"]),
                )
                if linha["presente"]:
                    inscricao.registrar_presenca()
                ouvinte.registrar_inscricao(inscricao)

        autor = self._papel_do_tipo(participante, "Autor")
        if autor:
            linhas = conn.execute(
                """
                SELECT t.* FROM trabalhos_academicos t
                JOIN trabalho_autores ta ON ta.trabalho_id = t.id
                WHERE ta.autor_participante_id = ?
                ORDER BY t.id
            """,
                (participante.id,),
            ).fetchall()
            for linha in linhas:
                autor.registrar_trabalho(self._trabalho_da_linha(linha))

        avaliador = self._papel_do_tipo(participante, "Avaliador")
        if avaliador:
            linhas = conn.execute(
                """
                SELECT * FROM trabalhos_academicos
                WHERE avaliador_participante_id = ? AND status IN (?, ?)
                ORDER BY id
            """,
                (
                    participante.id,
                    StatusTrabalho.APROVADO.value,
                    StatusTrabalho.REPROVADO.value,
                ),
            ).fetchall()
            for linha in linhas:
                avaliador.registrar_trabalho_avaliado(self._trabalho_da_linha(linha))

    def listar_participantes(self) -> List[Participante]:
        """Retorna os participantes que têm algum papel, em ordem alfabética, sem histórico."""
        with self._conectar() as conn:
            ids = [
                linha["id"]
                for linha in conn.execute(
                    "SELECT id FROM participantes ORDER BY nome"
                ).fetchall()
            ]
        participantes = (
            self.obter_participante_por_id(i, carregar_historico=False) for i in ids
        )
        return [p for p in participantes if p]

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

    def salvar_avaliacao(self, trabalho: TrabalhoAcademico, avaliador_id: int) -> None:
        """Grava o resultado da avaliação: status, nota, parecer e avaliador."""
        with self._conectar() as conn:
            conn.execute(
                """
                UPDATE trabalhos_academicos
                SET status = ?, nota_final = ?, parecer = ?, avaliador_participante_id = ?
                WHERE id = ?
            """,
                (
                    trabalho.status.value,
                    trabalho.nota_final,
                    trabalho.parecer,
                    avaliador_id,
                    trabalho.id,
                ),
            )

    def _trabalho_da_linha(self, linha) -> TrabalhoAcademico:
        """Monta um TrabalhoAcademico a partir de uma linha da tabela."""
        return TrabalhoAcademico(
            id=linha["id"],
            titulo=linha["titulo"],
            resumo=linha["resumo"],
            area_tematica=AreaTematica(linha["area_tematica"]),
            status=StatusTrabalho(linha["status"]),
            nota_final=linha["nota_final"],
            parecer=linha["parecer"] or "",
        )

    def obter_trabalho_por_id(self, trabalho_id: int) -> Optional[TrabalhoAcademico]:
        """Busca o trabalho já com os seus autores, ou None se não existir."""
        with self._conectar() as conn:
            linha = conn.execute(
                "SELECT * FROM trabalhos_academicos WHERE id = ?", (trabalho_id,)
            ).fetchone()
            if not linha:
                return None
            autor_ids = [
                l["autor_participante_id"]
                for l in conn.execute(
                    "SELECT autor_participante_id FROM trabalho_autores WHERE trabalho_id = ?",
                    (trabalho_id,),
                ).fetchall()
            ]
        trabalho = self._trabalho_da_linha(linha)
        for autor_id in autor_ids:
            participante = self.obter_participante_por_id(autor_id, carregar_historico=False)
            autor = self._papel_do_tipo(participante, "Autor")
            if autor:
                trabalho.adicionar_autor(autor)
        return trabalho

    def listar_trabalhos_pendentes(self) -> List[TrabalhoAcademico]:
        """Retorna os trabalhos com status SUBMETIDO (aguardando avaliação), já com os autores."""
        with self._conectar() as conn:
            ids = conn.execute(
                "SELECT id FROM trabalhos_academicos WHERE status = ?",
                (StatusTrabalho.SUBMETIDO.value,),
            ).fetchall()
        return [self.obter_trabalho_por_id(l["id"]) for l in ids]

    # =========================================================================
    # CERTIFICADO
    # =========================================================================
    def salvar_certificado(self, certificado: Certificado) -> None:
        """Salva o certificado na primeira emissão; se o código já existe, mantém a data original."""
        with self._conectar() as conn:
            nome_classe = certificado.__class__.__name__
            tipo = nome_classe.replace("Certificado", "")
            conn.execute(
                """
                INSERT OR IGNORE INTO certificados (
                    codigo_validacao, participante_id, data_emissao, tipo_certificado,
                    carga_horaria, titulo_trabalho, titulo_trabalho_avaliado
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    certificado.codigo_validacao,
                    certificado.participante.id,
                    certificado.data_emissao.isoformat(),
                    tipo,
                    getattr(certificado, "carga_horaria", None),
                    getattr(certificado, "titulo_trabalho", None),
                    getattr(certificado, "titulo_trabalho_avaliado", None),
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

        participante = self.obter_participante_por_id(
            linha["participante_id"], carregar_historico=False
        )
        if not participante:
            return None
        return self._certificado_da_linha(linha, participante)

    def certificados_emitidos(self, codigos) -> set[str]:
        """Retorna, entre os códigos informados, os que já têm certificado gravado."""
        codigos = list(codigos)
        if not codigos:
            return set()
        marcadores = ", ".join("?" * len(codigos))
        with self._conectar() as conn:
            linhas = conn.execute(
                f"SELECT codigo_validacao FROM certificados WHERE codigo_validacao IN ({marcadores})",
                codigos,
            ).fetchall()
        return {linha["codigo_validacao"] for linha in linhas}

    def listar_certificados(self, participante: Participante) -> List[Certificado]:
        """Retorna os certificados já emitidos ao participante, com a data da primeira emissão."""
        with self._conectar() as conn:
            linhas = conn.execute(
                "SELECT * FROM certificados WHERE participante_id = ? ORDER BY data_emissao",
                (participante.id,),
            ).fetchall()
        certificados = (self._certificado_da_linha(linha, participante) for linha in linhas)
        return [c for c in certificados if c]

    def _certificado_da_linha(self, linha, participante: Participante) -> Optional[Certificado]:
        """Monta a subclasse certa de Certificado a partir de uma linha da tabela."""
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
                titulo_trabalho_avaliado=linha["titulo_trabalho_avaliado"] or linha["titulo_trabalho"],
            )
        return None
