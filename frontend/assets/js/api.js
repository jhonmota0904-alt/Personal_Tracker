const URL_API = "http://127.0.0.1:5000/tarefas";

async function searchTasksAPI(filter = "") {
    try {
        const serverResponse = await fetch(URL_API + filter);

        if (!serverResponse.ok) {
            let error;
            try {error = await serverResponse.json();} catch {error = `HTTP ${serverResponse.status}`;}
            return {success: false, data: [], error}
        }

        const data = await serverResponse.json();
        return {
            success: true,
            data
        };
       

    } catch (error) {
        return {
            success: false,
            data: [],
            error: error.message
        }
    }
}

async function addTaskAPI(task) {
    try{
        const serverResponse = await fetch(URL_API, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(task)
        });
        return serverResponse.ok;
    } catch (error) {
        console.error("Unexpected error in adding to database:", error);
        return false;
    }
}

async function toggleTaskAPI(id) {
    try {
        const serverResponse = await fetch(`${URL_API}/${id}`, {method: 'POST'});
        return serverResponse.ok;
    } catch (error) {
        console.error("Unexpected error in updating task in database:", error);
        return false;
    }
}

async function deleteTaskAPI(id) {
    try {
        const serverResponse = await fetch(`${URL_API}/${id}`, {method: 'DELETE'});
        return serverResponse.ok;
    } catch (error) {
        console.error("Unexpected error in removing from database:", error);
        return false;
    }
}