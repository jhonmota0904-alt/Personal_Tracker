const URL_API = "http://127.0.0.1:5000/tasks";

async function searchTasksAPI(filter = "") {
    try {
        const serverResponse = await fetch(URL_API + filter);
        if (!serverResponse.ok) {
            let error = `HTTP ${serverResponse.status}`;
            try {
                const body = await serverResponse.json();   
                error = body?.error || error;
            } catch {}
            return {
                success: serverResponse.ok, 
                data: [], 
                responseStatus: serverResponse.status ,
                error
            }
        }
        const data = await serverResponse.json();
        return {
            success: serverResponse.ok,
            responseStatus: serverResponse.status,
            data
        };
       
    } catch (error) {
        return {
            success: false,
            data: [],
            responseStatus: 500,
            error: error.message
        };
    }
}

async function addTaskAPI(task) {
    try{
        const serverResponse = await fetch(URL_API, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(task)
        });
        let body = null;
        try { body = await serverResponse.json(); } catch {}
        return {
            success: serverResponse.ok,
            responseStatus: serverResponse.status,
            error: body?.error || null
        };
      
    } catch (error) {
        console.error("Unexpected error in adding to database:", error);
        return {
            success: false, 
            responseStatus: 500, 
            error: error.message};
    }
}

async function toggleTaskAPI(id) {
    try {
        const serverResponse = await fetch(`${URL_API}/${id}`, {method: 'PATCH'});
        return {success: serverResponse.ok, responseStatus: serverResponse.status};
    } catch (error) {
        console.error("Unexpected error in updating task in database:", error);
        return {success: false, responseStatus: 500};
    }
}

async function deleteTaskAPI(id) {
    try {
        const serverResponse = await fetch(`${URL_API}/${id}`, {method: 'DELETE'});
        return {success: serverResponse.ok, responseStatus: serverResponse.status};
    } catch (error) {
        console.error("Unexpected error in removing from database:", error);
        return {success: false, responseStatus: 500};
    }
}