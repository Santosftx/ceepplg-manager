
const botaoTema = document.getElementById("alternar-tema");
const corpo = document.body;

// Recuperar o tema escolhido anteriormente
const temaSalvo = localStorage.getItem("tracker-plg-tema");

if (temaSalvo === "claro") {
    corpo.classList.remove("tema-escuro");
}

// Atualizar o texto do botão
function atualizarBotao() {
    if (corpo.classList.contains("tema-escuro")) {
        botaoTema.textContent = "☀️ Tema claro";
    } else {
        botaoTema.textContent = "🌙 Tema escuro";
    }
}

atualizarBotao();

// Alternar entre os temas
botaoTema.addEventListener("click", () => {
    corpo.classList.toggle("tema-escuro");

    const temaAtual = corpo.classList.contains("tema-escuro")
        ? "escuro"
        : "claro";

    localStorage.setItem("tracker-plg-tema", temaAtual);

    atualizarBotao();
});



/* TRACKER PLG — Navegação entre páginas */

const linksMenu = document.querySelectorAll(".menu-lateral a");
const conteudoPrincipal = document.querySelector(".conteudo");

// Guardar o conteúdo original do painel
const painelOriginal = conteudoPrincipal.innerHTML;

/* TRACKER PLG — Gerador de computadores */

function gerarComputadores(computadores) {
    if (!computadores.length) {
        return '<p class="estado-pc">Nenhum computador cadastrado.</p>';
    }

    return computadores.map(pc => {
        const nome = String(pc.nome ?? "Computador");
        const cpu = Number(pc.cpu_percentual);
        const ram = Number(pc.ram_percentual);
        const discoLivre = Number(pc.disco_livre_gb);

        const formatar = valor =>
            Number.isFinite(valor) ? valor.toFixed(1) : "—";

        const ultima = pc.ultima_comunicacao
            ? new Date(pc.ultima_comunicacao + "Z")
            : null;

        const online = ultima &&
            !Number.isNaN(ultima.getTime()) &&
            Date.now() - ultima.getTime() < 180000 &&
            Date.now() >= ultima.getTime();

        const cartao = document.createElement("div");
        cartao.className = "computador";

        const titulo = document.createElement("strong");
        titulo.textContent = nome;

        const estado = document.createElement("span");
        estado.className = "estado-pc";
        estado.textContent = online ? "🟢 Online" : "🔴 Offline";

        const detalhes = document.createElement("span");
        detalhes.className = "estado-pc";
        detalhes.textContent =
            `CPU: ${formatar(cpu)}% | RAM: ${formatar(ram)}% | Disco livre: ${formatar(discoLivre)} GB`;

        function criarIndicador(rotulo, valor) {
    const indicador = document.createElement("div");
    indicador.className = "indicador-desempenho";

    const cabecalho = document.createElement("div");
    cabecalho.className = "rotulo";

    const nomeIndicador = document.createElement("span");
    nomeIndicador.textContent = rotulo;

    const percentual = document.createElement("span");
    percentual.textContent = Number.isFinite(valor)
        ? `${valor.toFixed(1)}%`
        : "Indisponível";

    cabecalho.append(nomeIndicador, percentual);

    const barra = document.createElement("div");
    barra.className = "barra-desempenho";

    const preenchimento = document.createElement("div");
    preenchimento.className = "preenchimento";

    if (Number.isFinite(valor)) {
        const porcentagem = Math.max(0, Math.min(100, valor));

        preenchimento.style.width = `${porcentagem}%`;

        if (porcentagem >= 90) {
            preenchimento.classList.add("critico");
        } else if (porcentagem >= 70) {
            preenchimento.classList.add("atencao");
        }
    } else {
        preenchimento.style.width = "0%";
    }

    barra.append(preenchimento);
    indicador.append(cabecalho, barra);

    return indicador;
}

const indicadorCPU = criarIndicador("CPU", cpu);
const indicadorRAM = criarIndicador("RAM", ram);

detalhes.textContent = `Disco livre: ${formatar(discoLivre)} GB`;

cartao.append(titulo, estado, indicadorCPU, indicadorRAM, detalhes);

        return cartao.outerHTML;
    }).join("");
}

const paginas = {
    painel: painelOriginal,

     computadores: `
        <h2>Computadores</h2>
        <p>Monitoramento dos equipamentos dos laboratórios.</p>

        <div id="lista-computadores">
            <p class="estado-pc">Carregando computadores...</p>
        </div>
    `,

    laboratorios: `
        <h2>Laboratórios</h2>
        <p>Gerenciamento dos laboratórios da escola.</p>

        <section class="secao-laboratorios">
            <h3>Laboratórios disponíveis</h3>
            <div class="laboratorio">💻 Laboratório de Informática</div>
            <div class="laboratorio">💻 Laboratório de Linguagens</div>
        </section>
    `,

        relatorios: `
        <h2>📊 Relatórios de Monitoramento</h2>
        <p>Acompanhe o desempenho e a conectividade dos laboratórios.</p>

        <section class="cartao">
            <h3>Período do relatório</h3>

            <label for="periodo-relatorio">Selecione o período:</label>
            <select id="periodo-relatorio">
                <option value="semanal">Últimos 7 dias</option>
                <option value="mensal">Últimos 30 dias</option>
            </select>
        </section>

        <section class="cartao">
            <h3>Indicadores por laboratório</h3>
            <div id="resumo-relatorios">
                Carregando relatórios...
            </div>
        </section>

        <section class="cartao">
            <h3>📈 Histórico de monitoramento</h3>
            <div id="graficos-relatorios">
                Os gráficos serão exibidos aqui.
            </div>
        </section>
    `,

    usuarios: `
        <h2>Usuários</h2>
        <p>Gerenciamento dos usuários do sistema.</p>

        <section class="secao-laboratorios">
            <h3>Usuários cadastrados</h3>
            <p>Em breve, administradores e coordenadores poderão consultar os usuários.</p>
        </section>
    `
};
async function carregarComputadoresReais() {
    const lista = document.getElementById("lista-computadores");

    try {
        const token = sessionStorage.getItem("tracker-plg-token");

        const resposta = await fetch("/api/computadores", {
            headers: {
                Authorization: `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            throw new Error(`HTTP ${resposta.status}`);
        }

        const computadores = await resposta.json();
const contador = document.getElementById("total-computadores");

if (contador) {
    contador.textContent = computadores.length;
}
        if (!lista || !document.body.contains(lista)) return;

        lista.className = "grade-computadores";
        lista.innerHTML = gerarComputadores(computadores);

    } catch (erro) {
        console.error("Erro ao carregar computadores:", erro.message);
        if (document.body.contains(lista)) {
            lista.textContent = "Não foi possível carregar os computadores.";
        }
    }
}
async function carregarRelatorios(periodo = "semanal") {
    const resumo = document.getElementById("resumo-relatorios");
    const graficos = document.getElementById("graficos-relatorios");

    if (!resumo || !graficos) return;

    resumo.textContent = "Carregando indicadores...";
    graficos.textContent = "Preparando gráficos...";

    try {
        const token = sessionStorage.getItem("tracker-plg-token");

        const resposta = await fetch(
            `/api/relatorios/resumo?periodo=${encodeURIComponent(periodo)}`,
            {
                headers: {
                    Authorization: `Bearer ${token}`
                }
            }
        );

        if (!resposta.ok) {
            throw new Error(`HTTP ${resposta.status}`);
        }

        const resultado = await resposta.json();
        const dados = resultado.dados;

        // Evita atualizar a tela se o usuário mudou de página.
        if (!document.body.contains(resumo)) return;

        if (!dados.length) {
            resumo.textContent = "Ainda não existem medições neste período.";
            graficos.textContent = "Sem dados para exibir.";
            return;
        }

        const laboratorios = [...new Set(
            dados.map(item => item.laboratorio)
        )];

        resumo.replaceChildren();

        for (const laboratorio of laboratorios) {
            const registros = dados.filter(
                item => item.laboratorio === laboratorio
            );

            const titulo = document.createElement("h4");
            titulo.textContent = laboratorio;
            resumo.appendChild(titulo);

            const ultimoValor = (campo) => {
    const validos = registros.filter(
        item => item[campo] !== null && item[campo] !== undefined
    );

    return validos.length
        ? validos[validos.length - 1][campo]
        : null;
};

const ping = ultimoValor("disponibilidade_percentual");
const latencia = ultimoValor("latencia_media_ms");
const memoria = ultimoValor("ram_disponivel_media_gb");

const indicadores = document.createElement("p");

indicadores.textContent =
    `📡 Ping: ${ping === null ? "Sem dados" : ping + "%"} | ` +
    `⏱️ Latência: ${latencia === null ? "Sem dados" : latencia + " ms"} | ` +
    `💾 RAM disponível: ${memoria === null ? "Sem dados" : memoria + " GB"}`;

resumo.appendChild(indicadores);
        }

        graficos.replaceChildren();

const indicadoresGrafico = [
    { campo: "disponibilidade_percentual", titulo: "📡 Ping", unidade: "%", maximo: 100 },
    { campo: "latencia_media_ms", titulo: "⏱️ Latência", unidade: " ms" },
    { campo: "ram_disponivel_media_gb", titulo: "💾 RAM disponível", unidade: " GB" }
];

for (const laboratorio of laboratorios) {
    const registros = dados
        .filter(item => item.laboratorio === laboratorio)
        .sort((a, b) => a.data.localeCompare(b.data));

    const tituloLab = document.createElement("h3");
    tituloLab.textContent = laboratorio;
    graficos.appendChild(tituloLab);

    for (const indicador of indicadoresGrafico) {
        const titulo = document.createElement("h4");
        titulo.textContent = indicador.titulo;
        graficos.appendChild(titulo);

        const validos = registros.filter(
            item => item[indicador.campo] != null
        );

        if (!validos.length) {
            const aviso = document.createElement("p");
            aviso.textContent = "Sem medições neste período.";
            graficos.appendChild(aviso);
            continue;
        }

        const maior = indicador.maximo ??
            Math.max(1, ...validos.map(item => item[indicador.campo]));

        for (const registro of validos) {
            const valor = registro[indicador.campo];

            const linha = document.createElement("div");
            linha.style.marginBottom = "12px";

            const legenda = document.createElement("div");
            legenda.textContent = `${registro.data}: ${valor}${indicador.unidade}`;

            const trilho = document.createElement("div");
            trilho.style.height = "10px";
            trilho.style.maxWidth = "450px";
            trilho.style.marginTop = "4px";
            trilho.style.background = "#e5e7eb";
            trilho.style.borderRadius = "8px";
            trilho.style.overflow = "hidden";

            const barra = document.createElement("div");
            barra.style.height = "100%";
            barra.style.width = `${Math.min(100, Math.max(0, valor / maior * 100))}%`;
            barra.style.background = "#2563eb";
            barra.style.borderRadius = "8px";

            trilho.appendChild(barra);
            linha.append(legenda, trilho);
            graficos.appendChild(linha);
        }
    }
}

    } catch (erro) {
        console.error("Erro ao carregar relatórios:", erro);

        if (document.body.contains(resumo)) {
            resumo.textContent = "Não foi possível carregar os relatórios.";
            graficos.textContent = "Verifique a conexão com o servidor.";
        }
    }
}
function abrirPagina(nomePagina) {
    if (!Object.hasOwn(paginas, nomePagina)) {
        nomePagina = "painel";
    }

    conteudoPrincipal.innerHTML = paginas[nomePagina];
    if (nomePagina === "relatorios") {
        const seletorPeriodo = document.getElementById("periodo-relatorio");

        seletorPeriodo.addEventListener("change", () => {
            carregarRelatorios(seletorPeriodo.value);
        });

        carregarRelatorios(seletorPeriodo.value);
    }
    if (nomePagina === "painel") {
    carregarComputadoresReais();
}

    if (nomePagina === "computadores") {
    carregarComputadoresReais();
}
if (window.atualizacaoComputadores) {
    clearInterval(window.atualizacaoComputadores);
}

if (nomePagina === "computadores") {
    window.atualizacaoComputadores = setInterval(() => {
        carregarComputadoresReais();
    }, 60000);
}
    linksMenu.forEach(link => {
        const ativo = link.dataset.pagina === nomePagina;

        link.classList.toggle("ativo", ativo);

        if (ativo) {
            link.setAttribute("aria-current", "page");
        } else {
            link.removeAttribute("aria-current");
        }
    });
}

linksMenu.forEach(link => {
    link.addEventListener("click", () => {
        abrirPagina(link.dataset.pagina);
    });
});

// Abrir a página indicada no endereço
const paginaInicial = window.location.hash.replace("#", "") || "painel";
abrirPagina(paginaInicial);

window.addEventListener("hashchange", () => {
    const pagina = window.location.hash.replace("#", "") || "painel";
    abrirPagina(pagina);
});
const botaoSair = document.getElementById("botao-sair");

if (botaoSair) {
    botaoSair.addEventListener("click", (evento) => {
        evento.preventDefault();

        sessionStorage.removeItem("tracker-plg-token");

        window.location.replace("login.html");
    });
}
async function testarComputadoresReais() {
    try {
        const token = sessionStorage.getItem("tracker-plg-token");

        const resposta = await fetch("/api/computadores", {
            headers: {
                Authorization: `Bearer ${token}`
            }
        });

        console.log("Tracker PLG — HTTP:", resposta.status);

        if (!resposta.ok) {
            console.error("Não foi possível consultar os computadores.");
            return;
        }

        const computadores = await resposta.json();
        console.table(computadores);

    } catch (erro) {
        console.error("Erro de conexão:", erro.message);
    }
}

testarComputadoresReais();
