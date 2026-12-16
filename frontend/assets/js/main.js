let currentFilter = "";
const btnSearch = document.getElementById('research');
const btnAdd = document.getElementById('store-btn');

function createTaskCard(task) {
    // Task card
    const card = document.createElement('div');
    card.classList.add("task-card");
    if (task.done) {
        card.classList.add("task-card--done");
    }
    card.dataset.id = task.id;

    // NAME
    const name = document.createElement('h3');
    name.textContent = task.name;

    // DESCRIPTION 
    const descriptionDiv = document.createElement('div');
    descriptionDiv.classList.add('task-description');

    const descriptionNode = document.createElement("p");
    descriptionNode.textContent = task.description ? task.description : "No description.";
    descriptionDiv.append(descriptionNode);

    // DATE
    const date = document.createElement('span');
    date.classList.add("task-date");
    date.textContent = `Date: ${task.date}`;

    // URGENCIES
    const urgencyDiv = document.createElement('div');
    urgencyDiv.classList.add('task-urgencies');

    if (task.urgencies.length === 0) {
        const noUrgency = document.createElement('p');
        noUrgency.classList.add("no-urgency-msg");
        noUrgency.textContent = "No urgency";
        urgencyDiv.append(noUrgency);
    }
    else {
        for (const urgencyString of task.urgencies) {
            const urgency = document.createElement('span');
            switch (urgencyString) {
                case ('later'):
                    urgency.classList.add('urgency-later');
                    break;
                case ('soon'):
                    urgency.classList.add('urgency-soon');
                    break;
                case ('now'):
                    urgency.classList.add('urgency-now');
                    break;
            }
            urgency.textContent = urgencyString;
            urgencyDiv.append(urgency);
        }
    }
    // BUTTONS
    const buttonsDiv = document.createElement('div');
    buttonsDiv.classList.add("task-btn");

    // delete button
    const deleteBtn = document.createElement('button');
    deleteBtn.type = "button";
    deleteBtn.classList.add("task-delete-btn");
    deleteBtn.setAttribute('aria-label', `Delete task: ${task.name}`);
    deleteBtn.textContent = "DELETE";
    buttonsDiv.append(deleteBtn);

    // finish ou continue button
    const finishBtn = document.createElement('button');
    finishBtn.type = "button"; 
    finishBtn.classList.add("task-done-btn");

    if (task.done) {
        finishBtn.setAttribute('aria-label', `Mark ${task.name} as not finished`);
        finishBtn.textContent = "CONTINUE";
    } else {
        finishBtn.setAttribute('aria-label', `Mark ${task.name} as finished`);
        finishBtn.textContent =  "FINISH";
    }
    
    buttonsDiv.append(finishBtn);
    
    // PUTTING ELEMENTS IN THE CORRECT ORDER INSIDE 'card'
    card.append(name, descriptionDiv, date, urgencyDiv, buttonsDiv);
    return card;
}

function renderTasks(taskList) {
    const viewBox = document.querySelector('.view-box');
    viewBox.replaceChildren();
    
    // ADDS TASKS TO .view-box
    taskList.forEach((task) => {
        const taskCard = createTaskCard(task);
        viewBox.append(taskCard);
    });
}

function renderMessage(message, type) {
    const viewBox = document.querySelector('.view-box');
    viewBox.replaceChildren();

    // ADDS A MESSAGE TO .view-box
    const msg = document.createElement('p');
    msg.classList.add(`${type}-message`);
    msg.textContent = message;
    viewBox.append(msg)
}

async function addTask(event) {
    event.preventDefault();

    // KEEPS FROM RUNNING MULTIPLE TIMES
    if (btnAdd.disabled) return;
    btnAdd.disabled = true;

    try {
        // USER VALUES
        const name = document.getElementById("task-name").value;
        const date = document.getElementById("task-date").value;
        const description = document.getElementById("task-description").value;

        const selectedUrgencies = Array.from(
            document.querySelectorAll('#form-add .urgencies-box input:checked'),
            checkbox => checkbox.value
        );
        
        // TASK OBJECT
        const newTask = {
            name: name,
            description: description,
            date: date,
            urgencies: selectedUrgencies, 
            done: false
        }

        // SAVING IN DATABASE
        const APIResponse = await addTaskAPI(newTask);
        switch (APIResponse.responseStatus) {
            case (201):
                showToast("New task added!", "success");
                await loadPage(currentFilter);
                event.target.reset();
                break;
            case (400):
                showToast(APIResponse.error || "Invalid data. Try again!", "invalid");
                break;
            case (500):
                showToast("OPS! Something went wrong while adding the task.", "error");
                break;
            default:
                showToast("OPS! Unexpected error.", "error");
                break;
        }
    } finally {
        btnAdd.disabled = false;
    }
}

async function deleteTask(id) {
    const userConfirmation = confirm("This will PERMANENTLY delete the selected task. Are you sure you want to continue?");
    
    // NO MISS CLICKING
    if (!userConfirmation) return;
   
    const APIResponse = await deleteTaskAPI(id);
    switch (APIResponse.responseStatus) {
        case (200):
            showToast("Task deleted!", "success");
            await loadPage(currentFilter);
            break;
        case (404):
            showToast("This task does not exist anymore.", "invalid");
            await loadPage(currentFilter);
            break;
        case (500):
            showToast("OPS! Something went wrong while deleting the task!", "error");
            await loadPage(currentFilter);
            break;
        default:
            showToast("OPS! Unexpected error.", "error");
            break;
    }
}

async function toggleTask(id) {
    const APIResponse = await toggleTaskAPI(id);

    switch (APIResponse.responseStatus) {
        case (200):
            showToast("Task updated!", "success");
            await loadPage(currentFilter);
            break;
        case (404):
            showToast("This task does not exist anymore.", "invalid");
            await loadPage(currentFilter);
            break;
        case (500):
            showToast("OPS! Something went wrong while updating the task!", "error");
            await loadPage(currentFilter);
            break;
        default:
            showToast("OPS! Unexpected error.", "error");
            break;
    }
}

async function filterTask(event) {
    event.preventDefault();
    // GETTING NAME
    const userInput = document.querySelector('#user-input').value.toLowerCase();

    // GETTING URGENCIES
    const selectedUrgencies = Array.from(
        document.querySelectorAll('#form-search .urgencies-box input:checked'),
        checkbox => checkbox.value
    );
    const urgencyToString = selectedUrgencies.join(",");

    // SETS THE GLOBAL CURRENT FILTER
    currentFilter = `?name=${encodeURIComponent(userInput)}&urgencies=${encodeURIComponent(urgencyToString)}`;
    await loadPage(currentFilter, true);   
}

async function loadPage(filter = "", userSearch = false) {
    btnSearch.disabled = true

    // LOADING AS DEFAULT STATE
    renderMessage("Loading...", "loading");

    try {
        const serverTasks = await searchTasksAPI(filter);
        // ERROR STATE
        if (!serverTasks.success) {
            showToast("OPS! Something went wrong in GETTING the tasks.", "error");
            renderMessage("It wasn't possible to search tasks. Try again.", "error");
            return;
        }
        // EMPTY STATE
        if (serverTasks.data.length === 0) {
            if (userSearch) showToast("No tasks were found. What about adding a new one?", "invalid");
            renderMessage("Nothing to show.", "empty");
            return;
        }

        // NORMAL STATE
        renderTasks(serverTasks.data);
    } finally {
        btnSearch.disabled = false;
    }
}

document.getElementById("form-add").addEventListener("submit", addTask);

document.getElementById("form-search").addEventListener("submit", filterTask);

document.querySelector('.view-box').addEventListener('click', async (event) => {
    // CARDS BUTTONS
    const btnDelete = event.target.closest('.task-delete-btn');
    const btnToggle = event.target.closest('.task-done-btn');
    
    if (btnDelete) { 
        if (btnDelete.disabled) return;
        btnDelete.disabled = true;
        try {
            const card = btnDelete.closest('.task-card');
            await deleteTask(card.dataset.id);
        } catch (error) {
            console.error("Error while deleting:", error);
            showToast("OPS! Unexpected error.", "error");
        } finally {
            btnDelete.disabled = false;
        }
    }

    else if (btnToggle) {
        if (btnToggle.disabled) return;
        btnToggle.disabled = true;
        try {
            const card = btnToggle.closest('.task-card');
            await toggleTask(card.dataset.id);
        } catch (error) {
            console.error("Error while toggling:", error);
            showToast("OPS! Unexpected error.", "error");
        } finally {
            btnToggle.disabled = false;
        }

    }
});

// LOADING INITIAL PAGE
loadPage();
