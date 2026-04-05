from datetime import datetime, timedelta
from functools import wraps
import json
import os
from urllib.parse import parse_qs, urlparse

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for

try:
    from .database import Database
except ImportError:
    from database import Database


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "curso-redes-flask-dev")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

db = Database()


def normalizar_video_url(video_url):
    if not video_url:
        return ""

    video_url = video_url.strip()
    if video_url.endswith(".mp4") or video_url.startswith("/static/"):
        return video_url

    parsed = urlparse(video_url)
    host = parsed.netloc.lower()
    path = parsed.path.strip("/")

    if "youtube.com" in host:
        if path.startswith("embed/"):
            video_id = path.split("/", 1)[1]
        elif path.startswith("shorts/"):
            video_id = path.split("/", 1)[1]
        else:
            video_id = parse_qs(parsed.query).get("v", [""])[0]

        if video_id:
            return f"https://www.youtube.com/embed/{video_id}"

    if "youtu.be" in host and path:
        video_id = path.split("/", 1)[0]
        return f"https://www.youtube.com/embed/{video_id}"

    return video_url


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Faça login para continuar.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def carregar_usuario_logado():
    usuario_id = session.get("usuario_id")
    if not usuario_id:
        return None
    return db.get_usuario(usuario_id)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        senha = request.form.get("senha", "")

        usuario = db.verificar_login(email, senha)
        if not usuario:
            return render_template("login.html", erro="Email ou senha inválidos")

        session.clear()
        session["usuario_id"] = usuario["id"]
        session["usuario_nome"] = usuario["nome"]
        session["usuario_email"] = usuario["email"]
        session.permanent = True
        flash("Login realizado com sucesso.", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html", sucesso=request.args.get("sucesso"))


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        confirmar_senha = request.form.get("confirmar_senha", "")

        if not nome or not email or not senha:
            return render_template("cadastro.html", erro="Preencha todos os campos.")
        if senha != confirmar_senha:
            return render_template("cadastro.html", erro="As senhas não coincidem.")
        if len(senha) < 6:
            return render_template("cadastro.html", erro="A senha deve ter no mínimo 6 caracteres.")

        usuario_id = db.criar_usuario(nome, email, senha)
        if not usuario_id:
            return render_template("cadastro.html", erro="Este email já está cadastrado.")

        flash("Cadastro realizado. Agora faça o login.", "success")
        return redirect(url_for("login"))

    return render_template("cadastro.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sessão encerrada.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    usuario = carregar_usuario_logado()
    modulos = db.get_progresso_usuario(usuario["id"])
    return render_template("dashboard.html", usuario=usuario, modulos=modulos)


@app.route("/modulo/<int:modulo_id>")
@login_required
def ver_modulo(modulo_id):
    modulo = db.get_modulo(modulo_id)
    if not modulo:
        flash("Módulo não encontrado.", "error")
        return redirect(url_for("dashboard"))

    quizzes = db.get_quizzes(modulo_id)
    simulacao = db.get_simulacao(modulo_id)

    simulacao_dict = None
    if simulacao:
        simulacao_dict = dict(simulacao)
        simulacao_dict["configuracao"] = json.loads(simulacao_dict["configuracao"] or "{}")

    modulo_dict = dict(modulo)
    modulo_dict["video_url"] = normalizar_video_url(modulo_dict.get("video_url", ""))

    return render_template(
        "modulo.html",
        modulo=modulo_dict,
        quizzes=[dict(quiz) for quiz in quizzes],
        simulacao=simulacao_dict,
    )


@app.route("/modulo/<int:modulo_id>/quiz", methods=["POST"])
@login_required
def enviar_quiz(modulo_id):
    quizzes = db.get_quizzes(modulo_id)
    if not quizzes:
        flash("Este módulo ainda não possui quiz.", "warning")
        return redirect(url_for("ver_modulo", modulo_id=modulo_id))

    respostas = {}
    for key, value in request.form.items():
        if key.startswith("questao_"):
            respostas[int(key.replace("questao_", ""))] = value

    acertos = 0
    questoes_detalhes = []
    for quiz in quizzes:
        questao_id = quiz["id"]
        resposta_usuario = respostas.get(questao_id, "")
        correta = resposta_usuario == quiz["resposta_correta"]
        if correta:
            acertos += 1

        questoes_detalhes.append(
            {
                "id": questao_id,
                "pergunta": quiz["pergunta"],
                "resposta_usuario": resposta_usuario,
                "resposta_correta": quiz["resposta_correta"],
                "correta": correta,
                "explicacao": quiz["explicacao"],
            }
        )

    total = len(quizzes)
    pontuacao = int((acertos / total) * 100) if total else 0
    db.salvar_progresso_quiz(session["usuario_id"], modulo_id, pontuacao)

    session["ultimo_quiz"] = {
        "modulo_id": modulo_id,
        "acertos": acertos,
        "total": total,
        "pontuacao": pontuacao,
        "questoes": questoes_detalhes,
    }
    return redirect(url_for("resultado_quiz", modulo_id=modulo_id))


@app.route("/modulo/<int:modulo_id>/quiz/resultado")
@login_required
def resultado_quiz(modulo_id):
    resultado = session.get("ultimo_quiz")
    if not resultado or resultado.get("modulo_id") != modulo_id:
        return redirect(url_for("ver_modulo", modulo_id=modulo_id))
    return render_template("resultado_quiz.html", resultado=resultado)


@app.route("/modulo/<int:modulo_id>/simulacao/<int:simulacao_id>")
@login_required
def ver_simulacao(modulo_id, simulacao_id):
    simulacao = db.get_simulacao_por_id(simulacao_id, modulo_id)
    if not simulacao:
        flash("Simulação não encontrada.", "error")
        return redirect(url_for("ver_modulo", modulo_id=modulo_id))

    simulacao_dict = dict(simulacao)
    simulacao_dict["configuracao"] = json.loads(simulacao_dict["configuracao"] or "{}")
    return render_template("simulacao_redes.html", simulacao=simulacao_dict, modulo_id=modulo_id)


@app.route("/modulo/<int:modulo_id>/simulacao/<int:simulacao_id>/concluir", methods=["POST"])
@login_required
def concluir_simulacao(modulo_id, simulacao_id):
    simulacao = db.get_simulacao_por_id(simulacao_id, modulo_id)
    if not simulacao:
        return jsonify({"success": False, "message": "Simulação não encontrada."}), 404

    db.salvar_progresso_simulacao(session["usuario_id"], modulo_id)
    return jsonify({"success": True, "message": "Simulação concluída com sucesso."})


@app.route("/perfil")
@login_required
def perfil():
    usuario_id = session["usuario_id"]
    usuario = db.get_usuario(usuario_id)
    stats = db.get_estatisticas_perfil(usuario_id)
    historico = db.get_historico_quizzes(usuario_id)
    return render_template("perfil.html", usuario=usuario, stats=stats, historico=historico)


@app.route("/certificado")
@login_required
def certificado():
    usuario_id = session["usuario_id"]
    resumo = db.get_resumo_certificado(usuario_id)
    if resumo["concluidos"] < resumo["total_modulos"]:
        flash("Complete todos os módulos para gerar o certificado.", "warning")
        return redirect(url_for("dashboard"))

    dados_certificado = {
        "nome": resumo["nome"],
        "data_inicio": resumo["data_cadastro"],
        "data_conclusao": datetime.now().strftime("%d/%m/%Y"),
        "carga_horaria": "40 horas",
        "curso": "Redes de Computadores",
        "codigo": f"REDES-{usuario_id}-{datetime.now().year}",
    }
    return render_template("certificado.html", certificado=dados_certificado)


@app.route("/api/anotacoes", methods=["POST"])
@login_required
def salvar_anotacao():
    dados = request.get_json(silent=True) or {}
    modulo_id = dados.get("modulo_id")
    texto = (dados.get("texto") or "").strip()

    if not modulo_id or not texto:
        return jsonify({"success": False, "message": "Informe o módulo e a anotação."}), 400

    db.adicionar_anotacao(session["usuario_id"], modulo_id, texto)
    return jsonify({"success": True, "message": "Anotação salva com sucesso."})


@app.route("/api/anotacoes/<int:modulo_id>")
@login_required
def get_anotacoes(modulo_id):
    anotacoes = db.get_anotacoes(session["usuario_id"], modulo_id)
    return jsonify([dict(anotacao) for anotacao in anotacoes])


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)