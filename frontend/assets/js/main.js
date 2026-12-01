function carregarTarefas() {
    // 1. pegar o valor da chave "tarefas" do localStorage
    //    (guarde numa variável, ex: const bruto)
    const bruto = localStorage.getItem("tarefas");

    // 2. se bruto for null (primeira vez), devolver []
    if (bruto === null) {
        return [];
    }

    // 3. se não, converter bruto de string para array com JSON.parse
    //    e devolver esse array
    try {
        const dados = JSON.parse(bruto);
        return Array.isArray(dados) ? dados : [];
    } catch {
        console.log("localStorage corrompido:", bruto);
        return [];
    }
}

function salvarTarefas(lista) {
    // 1. converter a lista (array) em string com JSON.stringify
    //    (pode ser direto dentro do setItem, ou numa variável)
    const bruto = JSON.stringify(lista);

    // 2. gravar no localStorage na chave "tarefas"
    localStorage.setItem("tarefas", bruto);
}

function criarCard(tarefa) {
    // 1. criar o container div com classe "task-card"
    //    (const card = document.createElement("div"))
    const card = document.createElement('div');
    card.classList.add("task-card");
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
        noTag.textContent = "Sem tags.";
        tagDiv.append(noTag);
    }
    else {
        for (const textoTag of tarefa.tags) {
            const tag = document.createElement('span');
            tag.textContent = textoTag;
            tagDiv.append(tag);
        }
    }
    // Botão de deletar
    const deleteBtn = document.createElement('button');
    deleteBtn.classList.add("task-del-btn")
    deleteBtn.textContent = "EXCLUIR";
    
    // 4. aninhar os filhos dentro do card (appendChild)
    card.append(nome, descricaoDiv, data, tagDiv, deleteBtn);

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

    // 3. Capturar as tags marcadas (é a parte mais chata, detalhes abaixo)
    const tagsDiv = Array.from(document.querySelector('.add-tag-selector').children);
    let selectedTags = [];

    tagsDiv.forEach((tag) => {
        const checkbox  = tag.children[0];
        if (checkbox  && checkbox .checked) {
            selectedTags.push(checkbox .value);
        }
    });
    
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
    const sucesso = await excluirTarefaAPI(ID);

    if (sucesso) {
        await iniciarApp();
    } else {
        alert("Erro ao excluir tarefa do sevidor")
    }
}

function filtrarTarefas(evento) {
    // 1. Impedir a página de recarregar (preventDefault)
    evento.preventDefault();

    // 2. Capturar o que foi digitado no input de busca (#user-input)
    //    (Dica: use .toLowerCase() para buscar sem diferenciar maiúsculas de minúsculas)
    const userInput = document.querySelector('#user-input').value.toLowerCase();

    // 3. Capturar as tags de filtro que estão marcadas (#a, #b, #c)
    //    (É a mesma lógica de array que você usou no form de adicionar)
    const tagsDiv = Array.from(document.querySelector('.search-tag-selector').children);
    let selectedTags = [];

    tagsDiv.forEach(tag => {
        const checkbox  = tag.children[0];
        if (checkbox  && checkbox .checked) {
            selectedTags.push(checkbox .value);
        }
    });

    // 4. Carregar a lista completa do armário (carregarTarefas)
    const lista = carregarTarefas();

    // 5. A MÁGICA: Criar uma "listaFiltrada" usando o .filter()
    //    A regra é: manter a tarefa se o NOME bater E a TAG bater.
    const listaFiltrada = lista.filter(tarefa => {
        const passouNoNome = tarefa.nome.toLowerCase().includes(userInput);
        let passouNaTag = true;
        if (selectedTags.length > 0) {
            passouNaTag = selectedTags.some( tag => tarefa.tags.includes(tag));
        }
        return (
            passouNoNome
            &&
            passouNaTag
        );
    });

    // 6. Atualizar a tela: renderizarTarefas(listaFiltrada)
    renderizarTarefas(listaFiltrada);
}

async function iniciarApp() {
    const tarefasDoServidor = await buscarTarefasAPI();
    renderizarTarefas(tarefasDoServidor);
}

document.getElementById("form-add").addEventListener("submit", adicionarTarefa);

//document.getElementById("form-search").addEventListener("submit", filtrarTarefas);

document.querySelector('.view-box').addEventListener('click', (evento) => {
    const botaoExcluir = evento.target.closest('.task-del-btn');
    
    if (botaoExcluir) { // Se o clique foi no botão (ou em algo dentro dele)
        const card = botaoExcluir.closest('.task-card');
        const ID = card.dataset.id;
        excluirTarefa(ID);
        console.log(`Tarefa de ID ${ID} excluida.`);
    }
});

iniciarApp();








