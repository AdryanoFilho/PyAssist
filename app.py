from flask import Flask, render_template, request, jsonify, redirect
from dotenv import load_dotenv
import google.generativeai as genai
import os
import json

load_dotenv()

app = Flask(__name__)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/pyassist")
def pyassist():
    return render_template("pyassist.html")


@app.route("/glossario")
def glossario():
    with open("data/glossario.json", "r", encoding="utf-8") as arquivo:
        termos = json.load(arquivo)

    return render_template("glossario.html", termos=termos)


@app.route("/adicionar_termo", methods=["POST"])
def adicionar_termo():
    novo_termo = request.form["termo"]
    nova_definicao = request.form["definicao"]

    with open("data/glossario.json", "r", encoding="utf-8") as arquivo:
        termos = json.load(arquivo)

    termos.append({
        "termo": novo_termo,
        "definicao": nova_definicao
    })

    with open("data/glossario.json", "w", encoding="utf-8") as arquivo:
        json.dump(termos, arquivo, ensure_ascii=False, indent=4)

    return redirect("/glossario")


@app.route("/apagar_termo/<int:indice>")
def apagar_termo(indice):
    with open("data/glossario.json", "r", encoding="utf-8") as arquivo:
        termos = json.load(arquivo)

    termos.pop(indice)

    with open("data/glossario.json", "w", encoding="utf-8") as arquivo:
        json.dump(termos, arquivo, ensure_ascii=False, indent=4)

    return redirect("/glossario")


@app.route("/editar_termo/<int:indice>", methods=["POST"])
def editar_termo(indice):
    termo_editado = request.form["termo"]
    definicao_editada = request.form["definicao"]

    with open("data/glossario.json", "r", encoding="utf-8") as arquivo:
        termos = json.load(arquivo)

    termos[indice]["termo"] = termo_editado
    termos[indice]["definicao"] = definicao_editada

    with open("data/glossario.json", "w", encoding="utf-8") as arquivo:
        json.dump(termos, arquivo, ensure_ascii=False, indent=4)

    return redirect("/glossario")


@app.route("/perguntar", methods=["POST"])
def perguntar():
    dados = request.get_json()
    pergunta = dados.get("pergunta", "")

    if not pergunta:
        return jsonify({"resposta": "Digite uma pergunta válida."})

    prompt = f"""
    Você é o PyAssist AI, um assistente especializado em Python para estudantes iniciantes.

    Responda sempre em HTML simples, sem Markdown e sem asteriscos.

    Use este formato:

    <h3>Título curto do assunto</h3>

    <p>Explique o conceito em 2 ou 3 linhas.</p>

    <p>Exemplo:</p>

    <pre><code>
    # código simples em Python
    codigo_aqui
    </code></pre>

    <p>Finalize explicando o exemplo em 2 ou 3 linhas.</p>

    Regras:
    - Use somente tags h3, p, pre e code.
    - O código deve ser curto.
    - Foque apenas em Python.
    - Não use texto muito longo.

    Pergunta:
    {pergunta}
    """

    try:
        resposta = model.generate_content(prompt)
        return jsonify({"resposta": resposta.text})

    except Exception as erro:
        erro_texto = str(erro)

    if "429" in erro_texto or "quota" in erro_texto.lower():
        return jsonify({
            "resposta": "A API do Gemini atingiu o limite de uso ou está sem cota disponível neste projeto. O sistema está funcionando, mas a chave atual precisa de cota liberada."
        })

    return jsonify({
        "resposta": "Ocorreu um erro ao gerar a resposta. Tente novamente."
    })


if __name__ == "__main__":
    app.run(debug=True)