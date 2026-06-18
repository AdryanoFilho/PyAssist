const sendButton = document.getElementById("sendButton");
const userInput = document.getElementById("userInput");
const messages = document.getElementById("messages");

sendButton.addEventListener("click", enviarMensagem);

userInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        enviarMensagem();
    }
});

async function enviarMensagem() {
    const pergunta = userInput.value.trim();

    if (pergunta === "") {
        return;
    }

    adicionarMensagem(pergunta, "user");
    userInput.value = "";

    const mensagemPensando = adicionarMensagem("Pensando...", "bot");

    try {
        const resposta = await fetch("/perguntar", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ pergunta: pergunta })
        });

        const dados = await resposta.json();

        mensagemPensando.innerHTML = dados.resposta;

    } catch (erro) {
        mensagemPensando.textContent = "Ocorreu um erro ao conectar com a IA.";
    }
}

function adicionarMensagem(texto, tipo) {
    const novaMensagem = document.createElement("div");

    novaMensagem.classList.add("message", tipo);

    const autor = document.createElement("strong");
    autor.textContent = tipo === "user" ? "Você" : "PyAssist AI";

    const conteudo = document.createElement("div");
    conteudo.classList.add("message-content");

    if (tipo === "bot") {
        conteudo.innerHTML = texto;
    } else {
        conteudo.textContent = texto;
    }

    novaMensagem.appendChild(autor);
    novaMensagem.appendChild(conteudo);

    messages.appendChild(novaMensagem);
    messages.scrollTop = messages.scrollHeight;

    return conteudo;
}

function abrirModal(id) {
    const modal = document.getElementById(id);

    if (modal) {
        modal.classList.add("ativo");
    }
}

function fecharModal(id) {
    const modal = document.getElementById(id);

    if (modal) {
        modal.classList.remove("ativo");
    }
}