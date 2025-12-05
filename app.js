function checkAuth() {
    console.log(sessionStorage["autenticado"])
    return sessionStorage["autenticado"];
}

checkAuth();

async function cadastrarUsuario() {
    const nome = document.getElementById("nome").value;
    //const municipio = document.getElementById("municipio").value;
    const email = document.getElementById("email").value;
    const senha = document.getElementById("senha").value;
    const papel_usuario = document.getElementById("perfil").value;

    const dados = { // dicionário com dados
        nome: nome,
        //municipio: municipio,
        email: email,
        senha: senha,
        papel_usuario: papel_usuario
    };

    try {
        const response = await fetch('http://localhost:5500/api/cadastrar-usuario', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(dados)
        }); //envia pro backend
        
        const resultado = await response.json();
        console.log('Resposta do backend:', resultado); //respostas no console
        
        if (resultado.success) {
            alert('Cadastro efetuado com sucesso!');
            setTimeout(() => window.location.href = "index.html", 1000);
        } else {
            alert('Erro ao efetar cadastro: ' + resultado.message);
        } //alerta do browser
    } catch (error) {
        console.error('Erro:', error);
        //alert('Erro de conexão com o servidor');
    } //erro
}

async function loginUsuario(){
    const email = document.getElementById("user").value;
    const senha = document.getElementById("pass").value;

    const dados = { // dicionário com dados
        email: email,
        senha: senha
    };

    try {
        const response = await fetch('http://localhost:5500/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(dados)
        }); //envia pro backend

        const resultado = await response.json();
        console.log('Resposta do backend:', resultado);
        if (resultado.success) {
            sessionStorage["autenticado"] = true;
            sessionStorage["user"] = email
            //sessionStorage para lembrar se o usuário está autenticado
            //as informações guardadas na sessionStorage serão excluídas ao fechar a janela/aba
            setTimeout(() => {
                window.location.href = "acompanhamento.html";
            }, 900);
        }
    } catch (error) {
        console.error('Erro:', error);
        //alert('Erro de conexão com o servidor');
    } //erro
}

function logout() {
    sessionStorage.clear()
    setTimeout(() => {
        window.location.href = "index.html";
    }, 900);
}

async function getSolicitacoes() {
    let dados = null;

    if (sessionStorage["autenticado"] == false) { return }
    const listEl  = document.getElementById("listaSolicitacoes");
    const filtroStatus = document.getElementById("filtroStatus");

    if (!listEl) return;

    fetch(`http://localhost:5500/api/acompanhamentos?email=${sessionStorage["user"]}`) // Replace with your API endpoint
    .then(response => {
      if (!response.ok) {
        throw new Error('Network response was not ok');
            }
            return response.json(); // Parse the JSON response
            })
            .then(data => {
            console.log('Data retrieved:', data);
            dados = data
            function filtrarESortear() {
            console.log("dados", dados)
            let list = dados
            return list;
        }

        function render() {
            const dados = filtrarESortear();
            listEl.innerHTML = "";

            if (dados.length === 0) {
            listEl.innerHTML = `<p class="help">Nenhuma solicitação encontrada.</p>`;
            return;
            }

            dados.forEach(s => {
            const li = document.createElement("div");
            li.className = "item";

            const status = s[3]
            const tag = `<span>${status}</span>`;

            li.innerHTML = `
                <div class="grid" style="grid-template-columns:1fr auto;align-items:center;">
                ${tag}
                </div>
                <div class="help">
                Agricultor/Cooperativa: ${s[4]} • Data: ${s[2]} • Município: ${s[1]}
                </div>
                <div class="top-actions" style="margin-top:8px; display:flex; gap:6px; flex-wrap:wrap;">
                <button class="btn btn-primary" onclick="avancarAcompanhamento('${s[0]}')">Avançar estágio</button>
                <button class="btn btn-primary" onclick="deletarPedido('${s[0]}')">Cancelar</button>
                </div>`;

            listEl.appendChild(li);
            });
        }
        render();
        return
    })
    .catch(error => {
      console.error('Error fetching data:', error);
    });

}

async function novaSolicitacao() {
    const municipio = document.getElementById("municipio").value;
    const uf = document.getElementById("uf").value;
    const user = sessionStorage["user"]

    const dados = { // dicionário com dados
        municipio: municipio,
        uf: uf,
        user: user
    };

    try {
        const response = await fetch('http://localhost:5500/api/novo_acompanhamento', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(dados)
        }); //envia pro backend

        const resultado = await response.json();
        console.log('Resposta do backend:', resultado);
        if (resultado.success) {
            //sessionStorage para lembrar se o usuário está autenticado
            //as informações guardadas na sessionStorage serão excluídas ao fechar a janela/aba
            setTimeout(() => {
                window.location.href = "acompanhamento.html";
            }, 900);
        }
    } catch (error) {
        console.error('Erro:', error);
        //alert('Erro de conexão com o servidor');
    } //erro
}

async function avancarAcompanhamento(idPedido) {
    if (!idPedido) {
        console.error('ID do pedido não fornecido');
        return;
    }

    console.log(idPedido)

    const dados = {
        id_pedido: idPedido
    };

    try {
        const response = await fetch('http://localhost:5500/api/atualizar-status', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(dados)
        });

        const resultado = await response.json();
        console.log('Resposta do backend:', resultado);
        
        if (resultado.success) {
            alert('Status atualizado com sucesso!');
            // Recarrega a lista de solicitações para mostrar os dados atualizados
            getSolicitacoes();
        } else {
            alert('Erro ao atualizar status: ' + resultado.message);
        }
    } catch (error) {
        console.error('Erro:', error);
        alert('Erro de conexão com o servidor');
    }
}

async function deletarPedido(idPedido) {
    if (!idPedido) {
        console.error('ID do pedido não fornecido');
        return;
    }

    // Confirmar com o usuário antes de deletar
    if (!confirm('Tem certeza que deseja deletar este pedido? Esta ação não pode ser desfeita.')) {
        return;
    }

    console.log(`Deletando pedido ID: ${idPedido}`);

    try {
        const response = await fetch(`http://localhost:5500/api/deletar-pedido/${idPedido}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const resultado = await response.json();
        console.log('Resposta do backend:', resultado);
        
        if (resultado.success) {
            alert('Pedido deletado com sucesso!');
            // Recarrega a lista de solicitações
            getSolicitacoes();
        } else {
            alert('Erro ao deletar pedido: ' + resultado.message);
        }
    } catch (error) {
        console.error('Erro:', error);
        alert('Erro de conexão com o servidor');
    }
}

