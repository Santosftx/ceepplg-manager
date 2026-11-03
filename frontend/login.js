
const formulario = document.getElementById("form-login");
const mensagem = document.getElementById("mensagem-login");
const botaoEntrar = formulario.querySelector('button[type="submit"]');

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    mensagem.textContent = "";
    botaoEntrar.disabled = true;
    botaoEntrar.textContent = "Entrando...";

    const email = document.getElementById("email").value.trim();
    const senha = document.getElementById("senha").value;

    try {
        const resposta = await fetch("/api/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, senha })
        });

        if (!resposta.ok) {
            if (resposta.status === 401) {
                throw new Error("E-mail ou senha incorretos.");
            }

            throw new Error("Não foi possível realizar o login.");
        }

        const dados = await resposta.json();

        if (!dados.access_token) {
            throw new Error("O servidor não retornou um token.");
        }

        // Temporário: mantém o token apenas nesta aba.
        sessionStorage.setItem(
            "tracker-plg-token",
            dados.access_token
        );

        window.location.href = "index.html";

    } catch (erro) {
        mensagem.textContent = erro.message;
    } finally {
        botaoEntrar.disabled = false;
        botaoEntrar.textContent = "Entrar";
    }
});
