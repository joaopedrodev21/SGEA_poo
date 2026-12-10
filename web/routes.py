from flask import Blueprint, abort, g, render_template, request, redirect, url_for, flash, send_file, session
from datetime import date, datetime
from functools import wraps
import io
import secrets

from fpdf import FPDF

from db import (
    inicializar_banco,
    RepositorioSGEA,
)
from dominio.atividade import Minicurso, Oficina, Palestra
from dominio.evento import Evento
from dominio.participante import (
    Autor,
    Avaliador,
    Organizador,
    Ouvinte,
    Participante,
)
from dominio.trabalho_academico import (
    AreaTematica,
    TrabalhoAcademico,
)

web_bp = Blueprint("web", __name__)

inicializar_banco()
repo = RepositorioSGEA()


def _popular_se_vazio():
    """Cria o evento de demonstração 2026, com três atividades, se ele ainda não existir."""
    if not repo.obter_evento_por_edicao("2026"):
        evento = Evento(
            "SGEA",
            "2026",
            date(2026, 12, 10),
            date(2026, 12, 20),
            date(2026, 12, 15),
        )
        evento_id = repo.salvar_evento(evento)

        repo.salvar_atividade(
            Palestra(
                codigo=1,
                titulo="POO na prática",
                data_hora=datetime(2026, 12, 11, 9, 0),
                carga_horaria=2,
                vagas_totais=50,
                palestrante="Prof. Carlos",
                auditorio="Auditório A",
            ),
            evento_id=evento_id,
        )
        repo.salvar_atividade(
            Oficina(
                codigo=2,
                titulo="Git Avançado",
                data_hora=datetime(2026, 12, 11, 14, 0),
                carga_horaria=3,
                vagas_totais=30,
                facilitador="Bia",
                material_necessario="Notebook",
            ),
            evento_id=evento_id,
        )
        repo.salvar_atividade(
            Minicurso(
                codigo=3,
                titulo="IA com Python",
                data_hora=datetime(2026, 12, 12, 9, 0),
                carga_horaria=4,
                vagas_totais=20,
                instrutor="Dr. Dias",
                laboratorio="Lab 1",
                exige_notebook=True,
            ),
            evento_id=evento_id,
        )


_popular_se_vazio()


def _usuario_logado():
    """Retorna o participante da sessão, carregado uma única vez por requisição."""
    if "usuario" not in g:
        participante_id = session.get("participante_id")
        g.usuario = repo.obter_participante_por_id(participante_id) if participante_id else None
    return g.usuario


def _papel(participante, tipo):
    """Retorna o papel do tipo pedido, ou None se o participante não o tiver."""
    if not participante:
        return None
    return next(
        (p for p in participante.papeis if p.obter_tipo_participacao() == tipo),
        None,
    )


@web_bp.app_context_processor
def _injetar_usuario():
    """Disponibiliza o usuário logado, os seus papéis e o token CSRF em todos os templates."""
    usuario = _usuario_logado()
    papeis = [p.obter_tipo_participacao() for p in usuario.papeis] if usuario else []
    csrf = session.setdefault("csrf", secrets.token_hex(16))
    return {"usuario": usuario, "papeis_usuario": papeis, "csrf_token": csrf}


@web_bp.before_app_request
def _verificar_csrf():
    """Recusa todo POST que não traga o token CSRF da sessão."""
    if request.method != "POST":
        return
    token = session.get("csrf")
    if not token or not secrets.compare_digest(request.form.get("csrf", ""), token):
        abort(400)


@web_bp.app_template_filter("data")
def _formatar_data(valor, formato="%d/%m/%Y"):
    """Formata datas no padrão brasileiro: {{ evento.data_inicio|data }}."""
    return valor.strftime(formato)


@web_bp.app_errorhandler(400)
def _requisicao_invalida(erro):
    """Página de erro para formulários expirados ou inválidos."""
    mensagem = "O formulário expirou ou é inválido. Volte, recarregue a página e tente de novo."
    return render_template("erro.html", titulo="Requisição inválida", mensagem=mensagem), 400


@web_bp.app_errorhandler(404)
def _nao_encontrado(erro):
    """Página de erro para endereços que não existem."""
    mensagem = "O endereço que você abriu não existe ou foi removido."
    return render_template("erro.html", titulo="Página não encontrada", mensagem=mensagem), 404


def exige_login(papel=None):
    """Protege a rota: exige login e, se informado, um papel específico."""
    def decorador(rota):
        """Envolve a rota com a verificação de acesso."""
        @wraps(rota)
        def envoltorio(*args, **kwargs):
            """Redireciona quem não pode acessar; senão chama a rota com o usuário."""
            usuario = _usuario_logado()
            if not usuario:
                flash("Entre com seu e-mail e CPF para continuar.", "danger")
                return redirect(url_for("web.login"))
            if papel and not _papel(usuario, papel):
                flash(f"Esta área é exclusiva para participantes com o papel de {papel}.", "danger")
                return redirect(url_for("web.index"))
            return rota(usuario, *args, **kwargs)
        return envoltorio
    return decorador


def _evento_ou_404(edicao, com_atividades=False):
    """Busca o evento pela edição ou responde 404."""
    evento = repo.obter_evento_por_edicao(edicao, com_atividades=com_atividades)
    if not evento:
        abort(404)
    return evento


def _atividade_ou_404(evento, codigo):
    """Busca a atividade na programação do evento ou responde 404."""
    atividade = next((a for a in evento.atividades if a.codigo == codigo), None)
    if not atividade:
        abort(404)
    return atividade


@web_bp.route("/")
def index():
    """Lista todos os eventos."""
    return render_template(
        "index.html", eventos=repo.listar_eventos(), hoje=date.today()
    )


@web_bp.route("/eventos/<edicao>")
def ver_evento(edicao):
    """Mostra o evento e a programação, com filtro opcional de atividades com vagas."""
    evento = _evento_ou_404(edicao, com_atividades=True)
    so_com_vagas = request.args.get("com_vagas") == "1"
    atividades = evento.listar_atividades_disponiveis() if so_com_vagas else evento.atividades
    usuario = _usuario_logado()
    inscritos = repo.listar_codigos_inscritos(usuario.id) if usuario else set()
    return render_template(
        "evento.html",
        evento=evento,
        atividades=atividades,
        inscritos=inscritos,
        ouvinte=_papel(usuario, "Ouvinte"),
        so_com_vagas=so_com_vagas,
        total_atividades=len(evento.atividades),
        total_com_vagas=len(evento.listar_atividades_disponiveis()),
    )


@web_bp.route("/eventos/novo", methods=["GET", "POST"])
@exige_login("Organizador")
def criar_evento(usuario):
    """Formulário do organizador para criar um evento."""
    if request.method == "POST":
        edicao = request.form["edicao"].strip()
        if repo.obter_evento_por_edicao(edicao):
            flash(f"Já existe um evento com a edição '{edicao}'. Escolha outra.", "danger")
            return render_template("novo_evento.html")
        try:
            evento = _papel(usuario, "Organizador").criar_evento(
                nome=request.form["nome"].strip(),
                edicao=edicao,
                data_inicio=date.fromisoformat(request.form["data_inicio"]),
                data_fim=date.fromisoformat(request.form["data_fim"]),
                prazo_submissao=date.fromisoformat(request.form["prazo_submissao"]),
            )
            repo.salvar_evento(evento)
            flash(f"Evento '{evento.nome} {evento.edicao}' criado. Agora adicione as atividades.", "success")
            return redirect(url_for("web.ver_evento", edicao=evento.edicao))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("novo_evento.html")


def _atividade_do_formulario(formulario, codigo):
    """Monta Palestra, Oficina ou Minicurso a partir do formulário."""
    comum = dict(
        codigo=codigo,
        titulo=formulario["titulo"].strip(),
        data_hora=datetime.fromisoformat(formulario["data_hora"]),
        carga_horaria=int(formulario["carga_horaria"]),
        vagas_totais=int(formulario["vagas_totais"]),
    )
    tipo = formulario.get("tipo")
    if tipo == "Oficina":
        return Oficina(
            **comum,
            facilitador=formulario["facilitador"],
            material_necessario=formulario["material_necessario"],
        )
    if tipo == "Minicurso":
        return Minicurso(
            **comum,
            instrutor=formulario["instrutor"],
            laboratorio=formulario["laboratorio"],
            exige_notebook="exige_notebook" in formulario,
        )
    return Palestra(
        **comum,
        palestrante=formulario["palestrante"],
        auditorio=formulario["auditorio"],
    )


@web_bp.route("/eventos/<edicao>/atividades/nova", methods=["GET", "POST"])
@exige_login("Organizador")
def criar_atividade(usuario, edicao):
    """Formulário do organizador para adicionar uma atividade ao evento."""
    evento = _evento_ou_404(edicao, com_atividades=True)
    if request.method == "POST":
        try:
            atividade = _atividade_do_formulario(request.form, repo.proximo_codigo_atividade())
            _papel(usuario, "Organizador").adicionar_atividade(evento, atividade)
            repo.salvar_atividade(atividade, evento_id=repo.obter_id_evento_por_edicao(edicao))
            flash(f"Atividade '{atividade.titulo}' adicionada.", "success")
            return redirect(url_for("web.ver_evento", edicao=edicao))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("nova_atividade.html", evento=evento)


@web_bp.route("/eventos/<edicao>/atividades/<int:codigo>/presenca", methods=["GET", "POST"])
@exige_login("Organizador")
def lista_presenca(usuario, edicao, codigo):
    """Lista os inscritos da atividade e salva de uma vez quem compareceu; presença com certificado emitido não pode ser retirada."""
    evento = _evento_ou_404(edicao, com_atividades=True)
    atividade = _atividade_ou_404(evento, codigo)
    codigos = {i.ouvinte.participante.id: i.ouvinte.codigo_certificado(i) for i in atividade.inscricoes}
    emitidos = repo.certificados_emitidos(codigos.values())
    com_certificado = {pid for pid, cod in codigos.items() if cod in emitidos}
    if request.method == "POST":
        organizador = _papel(usuario, "Organizador")
        presentes = {int(i) for i in request.form.getlist("presentes")}
        alteradas = 0
        for inscricao in atividade.inscricoes:
            participante_id = inscricao.ouvinte.participante.id
            compareceu = participante_id in presentes or participante_id in com_certificado
            if compareceu == inscricao.presente:
                continue
            if compareceu:
                organizador.registrar_presenca(inscricao)
            else:
                organizador.cancelar_presenca(inscricao)
            repo.salvar_inscricao(participante_id, codigo, presente=compareceu)
            alteradas += 1
        flash(f"Presenças salvas ({alteradas} alteração(ões)).", "success")
        return redirect(url_for("web.lista_presenca", edicao=edicao, codigo=codigo))
    return render_template(
        "presenca.html", evento=evento, atividade=atividade, com_certificado=com_certificado
    )


@web_bp.route("/entrar", methods=["GET", "POST"])
def login():
    """Formulário de login com e-mail e senha."""
    if request.method == "POST":
        usuario = repo.autenticar(request.form.get("email", ""), request.form.get("senha", ""))
        if usuario:
            session["participante_id"] = usuario.id
            flash(f"Olá, {usuario.nome}!", "success")
            return redirect(url_for("web.index"))
        flash("E-mail ou senha incorretos. Confira os dados ou faça seu cadastro.", "danger")
    return render_template("login.html")


@web_bp.route("/sair", methods=["POST"])
def sair():
    """Encerra a sessão do usuário."""
    session.pop("participante_id", None)
    flash("Você saiu da sua conta.", "success")
    return redirect(url_for("web.index"))


def _papel_do_formulario(formulario):
    """Monta o papel escolhido no cadastro com os campos daquele papel."""
    tipo = formulario.get("papel")
    if tipo == "Autor":
        return Autor(orcid=formulario["orcid"])
    if tipo == "Avaliador":
        return Avaliador(
            area_especialidade=AreaTematica[formulario["area_especialidade"]],
            titulacao=formulario["titulacao"],
        )
    if tipo == "Organizador":
        return Organizador()
    return Ouvinte(
        instituicao=formulario["instituicao"],
        possui_notebook="possui_notebook" in formulario,
    )


@web_bp.route("/participantes/cadastrar", methods=["GET", "POST"])
def cadastrar_participantes():
    """Cadastro de participante; ao concluir, já entra na conta."""
    if request.method == "POST":
        try:
            if len(request.form.get("senha", "")) < 6:
                raise ValueError("A senha precisa ter pelo menos 6 caracteres.")
            participante = Participante(
                id=repo.proximo_id_participante(),
                nome=request.form["nome"],
                email=request.form["email"],
                cpf=request.form["cpf"],
                papel=_papel_do_formulario(request.form),
            )
            repo.salvar_participante(participante, senha=request.form["senha"])
            session["participante_id"] = participante.id
            flash(f"Cadastro concluído. Olá, {participante.nome}!", "success")
            return redirect(url_for("web.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template(
        "participantes.html",
        papeis=("Ouvinte", "Autor", "Avaliador", "Organizador"),
        areas=list(AreaTematica),
    )


@web_bp.route("/eventos/<edicao>/atividades/<int:codigo>/inscrever", methods=["POST"])
@exige_login("Ouvinte")
def inscrever(usuario, edicao, codigo):
    """Inscreve o ouvinte logado na atividade."""
    evento = _evento_ou_404(edicao, com_atividades=True)
    atividade = _atividade_ou_404(evento, codigo)

    if codigo in repo.listar_codigos_inscritos(usuario.id):
        flash(f"Você já está inscrito em '{atividade.titulo}'.", "danger")
        return redirect(url_for("web.ver_evento", edicao=edicao))

    try:
        atividade.inscrever(_papel(usuario, "Ouvinte"))
        repo.salvar_inscricao(usuario.id, codigo)
        flash(f"Inscrição em '{atividade.titulo}' realizada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")

    return redirect(url_for("web.ver_evento", edicao=edicao))


@web_bp.route("/trabalhos/submeter", methods=["GET", "POST"])
@exige_login("Autor")
def submeter_trabalho(usuario):
    """Formulário do autor para submeter um trabalho a um evento com prazo aberto."""
    if request.method == "POST":
        edicao = request.form.get("edicao", "")
        evento = repo.obter_evento_por_edicao(edicao)
        if not evento:
            flash("Escolha um evento para submeter o trabalho.", "danger")
            return _formulario_submissao()

        trabalho = TrabalhoAcademico(
            id=repo.proximo_id_trabalho(),
            titulo=request.form.get("titulo"),
            resumo=request.form.get("resumo"),
            area_tematica=AreaTematica[request.form.get("area_tematica")],
        )

        try:
            _papel(usuario, "Autor").submeter_trabalho(evento, trabalho)
            repo.salvar_trabalho(
                trabalho,
                evento_id=repo.obter_id_evento_por_edicao(edicao),
                autor_id=usuario.id,
            )
            flash(f"Trabalho submetido ao evento {evento.nome} {evento.edicao}!", "success")
            return redirect(url_for("web.minha_participacao"))
        except ValueError as e:
            flash(str(e), "danger")

    return _formulario_submissao()


def _formulario_submissao():
    """Mostra o formulário de submissão, mantendo o que o autor já digitou."""
    eventos_abertos = [e for e in repo.listar_eventos() if e.prazo_submissao >= date.today()]
    return render_template(
        "submeter_trabalho.html", areas=list(AreaTematica), eventos=eventos_abertos
    )


@web_bp.route("/trabalhos/avaliar", methods=["GET", "POST"])
@exige_login("Avaliador")
def avaliar_trabalho(usuario):
    """Lista os trabalhos pendentes e registra a avaliação do avaliador logado."""
    if request.method == "POST":
        trabalho = repo.obter_trabalho_por_id(int(request.form.get("trabalho_id")))
        if not trabalho:
            flash("Trabalho não encontrado.", "danger")
            return redirect(url_for("web.avaliar_trabalho"))

        try:
            nota = float(request.form.get("nota", ""))
        except ValueError:
            nota = -1
        if not 0 <= nota <= 100:
            flash("A nota deve ser um número entre 0 e 100.", "danger")
            return redirect(url_for("web.avaliar_trabalho"))

        avaliador = _papel(usuario, "Avaliador")
        try:
            trabalho.atribuir_avaliador(avaliador)
            avaliador.avaliar_trabalho(
                trabalho, nota, request.form.get("parecer")
            )
            repo.salvar_avaliacao(trabalho, avaliador_id=usuario.id)
            resultado = "aprovado" if trabalho.esta_aprovado() else "reprovado"
            flash(f"Avaliação registrada: '{trabalho.titulo}' foi {resultado}.", "success")
        except ValueError as e:
            flash(str(e), "danger")

        return redirect(url_for("web.avaliar_trabalho"))

    return render_template(
        "avaliar_trabalho.html", trabalhos=repo.listar_trabalhos_pendentes()
    )


@web_bp.route("/minha-participacao")
@exige_login()
def minha_participacao(usuario):
    """Mostra o histórico de cada papel do usuário e os certificados a que ele tem direito hoje."""
    codigos = _codigos_de_direito(usuario)
    certificados = [c for c in repo.listar_certificados(usuario) if c.codigo_validacao in codigos]

    return render_template(
        "certificados.html",
        participante=usuario,
        certificados=certificados,
        ouvinte=_papel(usuario, "Ouvinte"),
        autor=_papel(usuario, "Autor"),
        avaliador=_papel(usuario, "Avaliador"),
    )


def _codigos_de_direito(usuario):
    """Emite os certificados a que o usuário tem direito, grava os novos e retorna os seus códigos."""
    emitidos = usuario.emitir_certificados()
    for certificado in emitidos:
        repo.salvar_certificado(certificado)
    return {c.codigo_validacao for c in emitidos}


@web_bp.route("/certificados/<codigo>/pdf")
@exige_login()
def baixar_certificado(usuario, codigo):
    """Gera o PDF de um certificado do próprio usuário."""
    certificado = repo.obter_certificado_por_codigo(codigo)
    if not certificado or codigo not in _codigos_de_direito(usuario):
        flash("Certificado não encontrado.", "danger")
        return redirect(url_for("web.minha_participacao"))

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", "B", 16)
    pdf.cell(0, 10, "CERTIFICADO SGEA", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(10)
    pdf.set_font("helvetica", "", 12)
    pdf.multi_cell(0, 10, certificado.gerar_texto())

    output = io.BytesIO()
    pdf.output(output)
    output.seek(0)

    return send_file(
        output,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"certificado_{codigo}.pdf",
    )
