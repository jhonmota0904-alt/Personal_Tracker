const URL_API = "http://127.0.0.1:5000/tarefas";

async function buscarTarefasAPI(filtros = "") {
    try {
        const resposta = await fetch(URL_API + filtros);

        if (!resposta) {
            throw new Error("Erro na requisição: "  + resposta.status);
        }

        const dados = await resposta.json();
        return dados;

    } catch (erro) {
        console.log(erro);
        return [];
    }
}

async function adicionarTarefaAPI(tarefa) {
    try{
        const resposta = await fetch(URL_API, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(tarefa)
        });
        return resposta.ok;
    } catch (erro) {
        console.error("Erro ao adicionar:", erro);
        return false;
    }
}

async function toggleConcluirAPI(id) {
    try {
        const resposta = await fetch(`${URL_API}/${id}`, {method: 'POST'});
        return resposta.ok;
    } catch (erro) {
        console.error("Erro ao editar tarefa:", erro);
        return false;
    }
}

async function excluirTarefaAPI(id) {
    try {
        const resposta = await fetch(`${URL_API}/${id}`, {method: 'DELETE'});
        return resposta.ok;
    } catch (erro) {
        console.error("Erro ao excluir tarefa:", erro);
        return false;
    }
}