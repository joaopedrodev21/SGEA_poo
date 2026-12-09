from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from datetime import date, datetime
import io

from fpdf import FPDF

from db import (
    inicializar_banco,
    RepositorioSGEA,
)
from dominio.atividade import Minicurso, Oficina, Palestra
from dominio.certificado import (
    CertificadoAvaliacao,
    CertificadoParticipacao,
    CertificadoTrabalho,
)
from dominio.evento import Evento
from dominio.participante import (
    AreaTematica,
    Autor,
    Avaliador,
    Ouvinte,
    Participante,
    StatusTrabalho,
    TrabalhoAcademico,
)

web_bp = Blueprint("web", __name__)

# Instanciar banco e repositório global
inicializar_banco()
repo = RepositorioSGEA()


# -------------------------------------------------------------------------
# Dados de demonstração caso o banco esteja vazio
# -------------------------------------------------------------------------
def _popular_se_vazio():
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


# -------------------------------------------------------------------------
# ROTAS
# -------------------------------------------------------------------------
@web_bp.route("/")
def index():
    evento = repo.obter_evento_por_edicao("2026")
    atividades = repo.listar_atividades()
    return render_template("index.html", evento=evento, atividades=atividades)


@web_bp.route("/participantes/cadastrar", methods=["GET", "POST"])
def cadastrar_participantes():
    if request.method == "POST":
        try:
            ouvinte = Ouvinte(instituicao=request.form["instituicao"])
            participante = Participante(
                id=int(request.form["id"]),
                nome=request.form["nome"],
                email=request.form["email"],
                cpf=request.form["cpf"],
                papel=ouvinte,
            )
            repo.salvar_participante(participante)
            flash(f"Participante '{participante.nome}' cadastrado com sucesso!", "success")
            return redirect(url_for("web.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("participantes.html")


@web_bp.route("/atividades/inscrever/<int:codigo>", methods=["POST"])
def inscrever(codigo):
    participante_id = int(request.form.get("participante_id"))
    participante = repo.obter_participante_por_id(participante_id)
    if not participante:
        flash("Participante não encontrado.", "danger")
        return redirect(url_for("web.index"))

    # Localiza o papel de Ouvinte deste participante
    ouvinte_papel = None
    for papel in participante.papeis:
        if papel.obter_tipo_participacao() == "Ouvinte":
            ouvinte_papel = papel
            break

    if not ouvinte_papel:
        flash("O participante não possui o papel de Ouvinte.", "danger")
        return redirect(url_for("web.index"))

    atividades = repo.listar_atividades()
    atividade = next((a for a in atividades if a.codigo == codigo), None)
    if not atividade:
        flash("Atividade não encontrada.", "danger")
        return redirect(url_for("web.index"))

    try:
        inscricao = atividade.inscrever(ouvinte_papel)
        repo.salvar_inscricao(participante_id, codigo)
        flash("Inscrição realizada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")

    return redirect(url_for("web.index"))


@web_bp.route("/trabalhos/submeter", methods=["GET", "POST"])
def submeter_trabalho():
    if request.method == "POST":
        participante_id = int(request.form.get("participante_id"))
        participante = repo.obter_participante_por_id(participante_id)
        if not participante:
            flash("Participante não encontrado.", "danger")
            return redirect(url_for("web.index"))

        autor_papel = None
        for papel in participante.papeis:
            if papel.obter_tipo_participacao() == "Autor":
                autor_papel = papel
                break

        if not autor_papel:
            flash("O participante não possui o papel de Autor.", "danger")
            return redirect(url_for("web.index"))

        evento = repo.obter_evento_por_edicao("2026")
        if not evento:
            flash("Evento não encontrado.", "danger")
            return redirect(url_for("web.index"))

        evento_id = repo.obter_id_evento_por_edicao("2026")

        trabalho = TrabalhoAcademico(
            id=int(request.form.get("id")),
            titulo=request.form.get("titulo"),
            resumo=request.form.get("resumo"),
            area_tematica=AreaTematica[request.form.get("area_tematica")],
        )

        try:
            autor_papel.submeter_trabalho(evento, trabalho)
            repo.salvar_trabalho(trabalho, evento_id=evento_id, autor_id=participante_id)
            flash("Trabalho submetido com sucesso!", "success")
        except ValueError as e:
            flash(str(e), "danger")

        return redirect(url_for("web.index"))

    return render_template("submeter_trabalho.html")


@web_bp.route("/trabalhos/avaliar", methods=["GET", "POST"])
def avaliar_trabalho():
    if request.method == "POST":
        participante_id = int(request.form.get("participante_id"))
        trabalho_id = int(request.form.get("trabalho_id"))
        nota = float(request.form.get("nota"))
        parecer = request.form.get("parecer")

        participante = repo.obter_participante_por_id(participante_id)
        if not participante:
            flash("Participante não encontrado.", "danger")
            return redirect(url_for("web.index"))

        avaliador_papel = None
        for papel in participante.papeis:
            if papel.obter_tipo_participacao() == "Avaliador":
                avaliador_papel = papel
                break

        if not avaliador_papel:
            flash("O participante não possui o papel de Avaliador.", "danger")
            return redirect(url_for("web.index"))

        trabalho = repo.obter_trabalho_por_id(trabalho_id)
        if not trabalho:
            flash("Trabalho não encontrado.", "danger")
            return redirect(url_for("web.index"))

        try:
            trabalho.atribuir_avaliador(avaliador_papel)
            avaliador_papel.avaliar_trabalho(trabalho, nota, parecer)
            evento_id = repo.obter_id_evento_por_edicao("2026")
            repo.salvar_trabalho(
                trabalho,
                evento_id=evento_id,
                autor_id=participante_id,
                avaliador_id=participante_id,
            )
            flash("Avaliação registrada com sucesso!", "success")
        except ValueError as e:
            flash(str(e), "danger")

        return redirect(url_for("web.index"))

    trabalhos = repo.listar_trabalhos_pendentes()
    return render_template("avaliar_trabalho.html", trabalhos=trabalhos)


@web_bp.route("/certificados")
def listar_certificados():
    participante_id = request.args.get("participante_id", type=int)
    if not participante_id:
        flash("Informe o ID do participante.", "danger")
        return redirect(url_for("web.index"))

    participante = repo.obter_participante_por_id(participante_id)
    if not participante:
        flash("Participante não encontrado.", "danger")
        return redirect(url_for("web.index"))

    certificados = participante.emitir_certificados()
    for cert in certificados:
        repo.salvar_certificado(cert)

    return render_template(
        "certificados.html",
        participante=participante,
        certificados=certificados,
    )


@web_bp.route("/certificados/<codigo>/pdf")
def baixar_certificado(codigo):
    certificado = repo.obter_certificado_por_codigo(codigo)
    if not certificado:
        flash("Certificado não encontrado.", "danger")
        return redirect(url_for("web.index"))

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "CERTIFICADO SGEA", ln=True, align="C")
    pdf.ln(10)
    pdf.set_font("Arial", "", 12)

    texto = certificado.gerar_texto()
    for linha in texto.split("\n"):
        pdf.cell(0, 10, linha, ln=True)

    output = io.BytesIO()
    pdf.output(output)
    output.seek(0)

    return send_file(
        output,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"certificado_{codigo}.pdf",
    )
