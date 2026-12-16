from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
from backend import database
import json
import logging
from logging.handlers import RotatingFileHandler
from backend.paths import LOGS_DIR

# creating app
app = Flask(__name__)
app.json.ensure_ascii = False
CORS(app, origins=["http://127.0.0.1:5500", "http://localhost:5500"])

# Importing log path
LOG_PATH = LOGS_DIR / 'personal_tracker.log'

# configure logger
app.logger.setLevel(logging.INFO)
handler = RotatingFileHandler(LOG_PATH, maxBytes=100000, backupCount=3, encoding='utf-8')
formatter = logging.Formatter('[%(asctime)s] %(levelname)s in %(module)s: %(message)s', datefmt='%d/%m/%Y %H:%M:%S')
handler.setFormatter(formatter)
app.logger.addHandler(handler)


VALID_URGENCIES = {"later", "soon", "now"}

# Routes and functions
@app.route("/tasks", methods=['GET'])
def search_tasks():
    try:
        name_raw = request.args.get("name")
        urgencies_raw = request.args.get("urgencies")
        
        name = (name_raw or "").strip()
        urgencies = (urgencies_raw or "").strip()
                
        tasks = database.get_tasks(name=name, urgencies=urgencies)

        if tasks is False:
            app.logger.error("GET /tasks: Error searching from database")
            return jsonify({"error": "Error searching from database"}), 500
        return jsonify(tasks), 200
    
    except Exception:
        app.logger.exception('GET /tasks: Unexpected error while searching in database')
        return jsonify({"error": "Error while searching in database"}), 500
    

@app.route("/tasks", methods=['POST'])
def add_task():
    try:
        # Get and validate the url 
        data = request.get_json(silent=True)

        if data is None:
            app.logger.warning("POST /tasks: No Body was found")
            return jsonify({"error": "Invalid body: Verify Content-Type"}), 400
                
        if not isinstance(data, dict):
            app.logger.warning("POST /tasks: Body is not valid JSON")
            return jsonify({"error": "Body must be a JSON object"}), 400

        if "name" not in data.keys() or "date" not in data.keys():
            return jsonify({"error": "Invalid body: body must have 'name' and 'date'"}), 400
        
        # Name validation
        name_raw = data.get("name") 
        if not isinstance(name_raw, str):
            return jsonify({"error": "The field 'name' must be a string"}), 400
        
        name = name_raw.strip()
        if not name:
            return jsonify({"error": "The field 'name' is required"}), 400

        if len(name) > 100:
            return jsonify({"error": "The field 'name' can not have more than 100 characters"}), 400
        
        # Description validation 
        description_raw = data.get("description", "")
        if not isinstance(description_raw, str):
            return jsonify({"error": "The field 'description' must be a string"}), 400

        description = description_raw.strip()
        if len(description) > 300:
            return jsonify({"error": "The field 'description' can not have more than 300 characters"}), 400

        # Date validation
        date_raw = data.get("date")
        if not isinstance(date_raw, str):
            return jsonify({"error": "The field 'date' must be a string"}), 400

        date = (date_raw or "").strip()
        if not date:
            return jsonify({"error": "The field 'date' is required"}), 400

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return jsonify({"error": "The field 'date' must be in 'YYYY-MM-DD' format"}), 400

        # Turns urgencies list into json
        urgencies = data.get("urgencies", [])
        if not urgencies:
            return jsonify({"error": "At least one urgency is required"}), 400
        if not isinstance(urgencies, list):
            return jsonify({"error": "The field 'urgencies' must be a list"}), 400
        if not all(isinstance(urgency, str) for urgency in urgencies):
            return jsonify({"error": "Each 'urgency' in 'urgencies' must be a string"}), 400
        # Urgency value validation
        if not all(u in VALID_URGENCIES for u in urgencies):
            return jsonify({"error": "Urgencies must be one of: later, soon, now"}), 400
        
            
        urgencies_json = json.dumps(urgencies)

        # Status 
        done_raw = data.get("done", False)
        if not isinstance(done_raw, bool):
            return jsonify({"error": "The field 'done' must be boolean"}), 400
        done = int(done_raw)

        # Creating the tuple
        new_task = (
            name, 
            description, 
            date, 
            urgencies_json, 
            done
        )

        # Try to insert into the database 
        if not database.save_task([new_task]):
            app.logger.error("POST /tasks: It was not possible to save the data in the database")
            return jsonify({"error": "Internal error in saving the data"}), 500

        return jsonify({"message": "Task successfully saved"}), 201
    
    except Exception:
        app.logger.exception("POST /tasks: Error trying to save data")
        return jsonify({"error": "Internal error in processing the request"}), 500


@app.route("/tasks/<int:id>", methods=['PATCH'])
def update_task(id):
    try:
        db_response =  database.toggle_status(id)

        if db_response is None:
            return jsonify({"fail": f"No item with id-{id} found."}), 404
        elif db_response is False:
            return jsonify({"error": "Internal error in updating the data"}), 500
        else:
            return jsonify({"message": f"Item with id-{id} updated."}), 200
        
    except Exception:
        app.logger.exception("PATCH /tasks/<int:id>: Error trying to update data")
        return jsonify({"error": f"Internal error in processing the request"}), 500

        
@app.route("/tasks/<int:id>", methods=['DELETE'])
def delete_task_router(id: int):
    try:
        db_response = database.delete_task(id)

        if db_response is None:
            return jsonify({"fail": f"No item with id-{id} found"}), 404
        elif db_response is False:
            return jsonify({"error": "Internal error in deleting the data"}), 500
        else:
            return jsonify({"message": f"Item with id-{id} deleted."}), 200

    except Exception:
        app.logger.exception("DELETE /tasks/<int:id>: Error trying to delete data")
        return jsonify({"error": "Internal error in processing the request"}), 500


if __name__ == '__main__':
    database.create_table()
    app.run(debug=True, port=5000)
