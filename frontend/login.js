
const formulario = document.getElementById("form-login");
const mensagem = document.getElementById("mensagem-login");

formulario.addEventListener("submit", (evento) => {
    evento.preventDefault();

    mensagem.textContent =
        "A autenticação com o servidor será integrada em breve.";
});
