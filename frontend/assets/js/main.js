function criarCard(tarefa) {
    // 1. criar o container div com classe "task-card"
    //    (const card = document.createElement("div"))
    const card = document.createElement('div');
    card.classList.add("task-card");

    if (tarefa.concluida) {
        card.classList.add("task-concluida");
    }
    card.dataset.id = tarefa.id;

    // 2. criar cada filho (h3, span, div, p) e preencher com dados da tarefa
    //    (atenção: usar .textContent, NÃO .innerHTML, para texto vindo do usuário)
    const nome = document.createElement('h3');
    nome.textContent = tarefa.nome;

    const descricaoDiv = document.createElement('div');
    descricaoDiv.classList.add('task-dscrpt');

    const descricao = document.createElement("p");
    descricao.textContent = tarefa.descricao ? tarefa.descricao : "Sem descrição.";
    descricaoDiv.append(descricao);

    const data = document.createElement('span');
    data.classList.add("task-date");
    data.textContent = `Data: ${tarefa.data}`;

    const tagDiv = document.createElement('div');
    tagDiv.classList.add('task-tags');

    // 2.1 adiciona cada tag dentro de um span de anexa elas dentro de tagDiv
    if (tarefa.tags.length === 0) {
        const noTag = document.createElement('p');
        noTag.classList.add("no-tag-msg");
        noTag.textContent = "Sem tags";
        tagDiv.append(noTag);
    }
    else {
        for (const textoTag of tarefa.tags) {
            const tag = document.createElement('span');
            tag.textContent = textoTag;
            tagDiv.append(tag);
        }
    }
    // Div dos botões
    const buttonDiv = document.createElement('div');
    buttonDiv.classList.add("task-btn");

    // Botão de deletar
    const deleteBtn = document.createElement('button');
    deleteBtn.classList.add("task-del-btn")
    deleteBtn.textContent = "EXCLUIR";
    buttonDiv.append(deleteBtn);

    // Botão para marcar como concluido
    const concluirBtn = document.createElement('button');
    concluirBtn.classList.add("task-finished-btn");
    concluirBtn.textContent = tarefa.concluida? "CONTINUAR" : "FINALIZAR";
    buttonDiv.append(concluirBtn);
    
    // 4. aninhar os filhos dentro do card (appendChild)
    card.append(nome, descricaoDiv, data, tagDiv, buttonDiv);

    // 5. devolver o card
    return card;
}

function renderizarTarefas(lista) {
    // 1. selecionar o container .view-box e guardar numa variável
    //    (dica: const viewBox = document.querySelector(".view-box"))
    const viewBox = document.querySelector('.view-box');

    // 2. limpar a tela antes de desenhar as novas tarefas
    //    (viewBox.innerHTML = "")
    viewBox.innerHTML = "";

    if (lista.length === 0) {
        const mensagemVazia = document.createElement('p');
        mensagemVazia.classList.add("sem-tarefa-msg")
        mensagemVazia.textContent = "Nenhuma tarefa encontrada. Que tal criar uma nova ou mudar o filtro?";
        viewBox.append(mensagemVazia);
        return; 
    }

    // 3. para cada tarefa da lista:
    //    - chamar criarCard(tarefa)
    //    - fazer appendChild no viewBox
    //    (dica: lista.forEach(tarefa => { ... }))
    lista.forEach((tarefa) => {
        const element = criarCard(tarefa);
        viewBox.append(element);
    });
}

async function adicionarTarefa(evento) {
    // 1. Impedir que a página recarregue (event.preventDefault)
    evento.preventDefault();
    // 2. Capturar os valores digitados no form (nome, data, descrição)
    const name = document.getElementById("task-name").value;
    const date = document.getElementById("task-date").value;
    const description = document.getElementById("task-description").value;

    // 3. Capturar as tags marcadas 
    const selectedTags = Array.from(
        document.querySelectorAll('#form-add .tags-box input:checked'),
        checkbox => checkbox.value
    );
    
    // 4. Montar o objeto novaTarefa
    const novaTarefa = {
        nome: name,
        descricao: description,
        data: date,
        tags: selectedTags, 
        concluida: false
    }

    // 5. Lógica de salvar: carregar lista -> adicionar novaTarefa -> salvar lista
    const sucesso = await adicionarTarefaAPI(novaTarefa);

    if (sucesso) {
        // 6. Atualizar a tela (renderizar)
        await iniciarApp();
        // 7. Limpar o formulário
        evento.target.reset();
    } else {
        alert("Erro ao salvar tarefa no servidor")
    }
}

async function excluirTarefa(ID) {
    const confirmacao = confirm("Tem certeza que quer excluir essa tarefa?");
    if (!confirmacao) return;

    const sucesso = await excluirTarefaAPI(ID);

    if (sucesso) {
        await iniciarApp();
    } else {
        alert("Erro ao excluir tarefa do sevidor")
    }
}

async function toggleTarefa(id) {
    const sucesso = await toggleConcluirAPI(id);

    if (sucesso) {
        await iniciarApp();
    } else {
        alert("Erro ao marcar tarefa como concluida")
    }
}

async function filtrarTarefas(evento) {
    // 1. Impedir a página de recarregar (preventDefault)
    evento.preventDefault();

    // 2. Capturar o que foi digitado no input de busca (#user-input)
    //    (Dica: use .toLowerCase() para buscar sem diferenciar maiúsculas de minúsculas)
    const userInput = document.querySelector('#user-input').value.toLowerCase();

    // 3. Capturar as tags de filtro que estão marcadas (#a, #b, #c)
    //    (É a mesma lógica de array que você usou no form de adicionar)
    const selectedTags = Array.from(
        document.querySelectorAll('#form-search .tags-box input:checked'),
        checkbox => checkbox.value
    );

    const tagString = selectedTags.join(",");
  
    const variaveis = `?nome=${encodeURIComponent(userInput)}&tags=${encodeURIComponent(tagString)}`;
    const listaFiltrada = await buscarTarefasAPI(variaveis);

    // 5. Atualizar a tela: renderizarTarefas(listaFiltrada)
    renderizarTarefas(listaFiltrada);
}

async function iniciarApp() {
    const tarefasDoServidor = await buscarTarefasAPI();
    renderizarTarefas(tarefasDoServidor);
}



document.getElementById("form-add").addEventListener("submit", adicionarTarefa);

document.getElementById("form-search").addEventListener("submit", filtrarTarefas);

document.querySelector('.view-box').addEventListener('click', (evento) => {
    const botaoExcluir = evento.target.closest('.task-del-btn');
    const botaoConcluir = evento.target.closest('.task-finished-btn');
    
    if (botaoExcluir) { // Se o clique foi no botão (ou em algo dentro dele)
        const card = botaoExcluir.closest('.task-card');
        const ID = card.dataset.id;
        excluirTarefa(ID);
    }

    else if (botaoConcluir) {
        const card = botaoConcluir.closest('.task-card');
        const ID = card.dataset.id;
        toggleTarefa(ID);
    }
});

iniciarApp();








