# TESTING GET
def test_get_task_empty(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json == []

def test_get_task_by_name_and_urgency(client, valid_task_payload):
    client.post('/tasks', json=valid_task_payload)

    response = client.get('/tasks?name=Buy%20groceries&urgencies=soon')

    assert len(response.json) == 1
    assert response.json[0]["name"] == "Buy groceries"

def test_get_task_by_name_only(client, valid_task_payload):
    client.post('/tasks', json=valid_task_payload)

    response = client.get('/tasks?name=Buy%20groceries')

    assert len(response.json) == 1
    assert response.json[0]["name"] == "Buy groceries"

def test_get_task_by_urgency_only(client, valid_task_payload):
    client.post('/tasks', json=valid_task_payload)

    response = client.get('/tasks?urgencies=soon')

    assert len(response.json) == 1
    assert response.json[0]["name"] == "Buy groceries"

def test_lost_connection(client, monkeypatch):
    def mock_get_tasks(*args, **kwargs):
        raise Exception('fake db error')

    monkeypatch.setattr("backend.database.get_tasks", mock_get_tasks)

    response = client.get('/tasks')

    assert response.status_code == 500
    assert response.json["error"] == "Error while searching in database"
    
# TESTING CREATE
def test_create_task_success(client, valid_task_payload):
    response = client.post('/tasks', json=valid_task_payload)

    assert response.status_code == 201
    assert response.json["message"] == "Task successfully saved"

def test_create_task_with_body_not_json(client):
    invalid_task_data = ["Buy groceries", "Milk, eggs, bread"]

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "Body must be a JSON object"

def test_create_task_missing_name(client):
    invalid_task_data = {
        "date": "2026-12-25"
    }

    response = client.post('/tasks', json=invalid_task_data)
    
    assert response.status_code == 400
    assert "Invalid body" in response.json["error"]

def test_create_task_missing_date(client):
    invalid_task_data = {
        "name": "Buy groceries"
    }

    response = client.post('/tasks', json=invalid_task_data)
    
    assert response.status_code == 400
    assert "Invalid body" in response.json["error"]

def test_create_task_missing_name_and_date(client):
    invalid_task_data = {}

    response = client.post('/tasks', json=invalid_task_data)
    
    assert response.status_code == 400
    assert "Invalid body" in response.json["error"]

def test_create_task_with_invalid_date(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": "35-13-2026"
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "The field 'date' must be in 'YYYY-MM-DD' format"

def test_create_task_with_date_not_str(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": 2026
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "The field 'date' must be a string"

def test_create_task_with_invalid_urgency_value(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": "2026-12-25",
        "urgencies": ["pink"]
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "Urgencies must be one of: later, soon, now"

def test_create_task_with_invalid_urgency_in_list(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": "2026-12-25",
        "urgencies": ["soon", 1]
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "Each 'urgency' in 'urgencies' must be a string"

def test_create_task_with_invalid_name(client):
    invalid_task_data = {
        "name": "Buy groceries" * 20,
        "date": "2026-12-25"
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "The field 'name' can not have more than 100 characters"

def test_create_task_with_invalid_description(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": "2026-12-25",
        "description": "L" * 400
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "The field 'description' can not have more than 300 characters"

def test_create_task_with_invalid_done(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": "2026-12-25",
        "urgencies": ["soon"],
        "done": "False"
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "The field 'done' must be boolean"

def test_create_task_without_urgency(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": "2026-12-25",
        "urgencies": []
    }

    response = client.post('/tasks', json=invalid_task_data)
        
    assert response.status_code == 400
    assert response.json["error"] == "At least one urgency is required"

def test_create_task_with_urgency_not_list(client):
    invalid_task_data = {
        "name": "Buy groceries",
        "date": "2026-12-25",
        "urgencies": ""
    }
    response = client.post('/tasks', json=invalid_task_data)

    assert response.status_code == 400
    assert response.json["error"] == "The field 'urgencies' must be a list"

# TESTING UPDATE
def test_toggle_with_valid_id(client, valid_task_payload):
    client.post('/tasks', json=valid_task_payload)
    task_id = client.get('/tasks').json[0]["id"]

    response = client.patch(f'/tasks/{task_id}')

    assert response.status_code == 200
    assert f"Item with id-{task_id} updated" in response.json["message"] 

def test_toggle_with_invalid_id(client, valid_task_payload):
    client.post('/tasks', json=valid_task_payload)

    response = client.patch('/tasks/999')
    
    assert response.status_code == 404
    assert "No item with id-999 found" in response.json["fail"] 

# TESTING DELETE
def test_delete_with_valid_id(client, valid_task_payload):
    client.post('/tasks', json=valid_task_payload)
    task_id = client.get('/tasks').json[0]["id"]

    response = client.delete(f'/tasks/{task_id}')
    
    assert response.status_code == 200
    assert f"Item with id-{task_id} deleted" in response.json["message"] 

def test_delete_with_invalid_id(client, valid_task_payload):
    client.post('/tasks', json=valid_task_payload)

    response = client.delete('/tasks/999')
    
    assert response.status_code == 404
    assert "No item with id-999 found" in response.json["fail"] 

