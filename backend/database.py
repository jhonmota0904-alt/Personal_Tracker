import sqlite3
import json
from pathlib import Path
from typing import Literal
from backend.paths import DB_PATH
from backend.services.logger import create_logger

# Addressing logger
logger = create_logger(Path(__file__).stem)

# Connection with database
def _db_connect() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)

# Creating table
def create_table() -> None:
    con = None
    try:
        with _db_connect() as con:
            cur = con.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS task(
                    id INTEGER PRIMARY KEY NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    date TEXT NOT NULL,
                    urgencies TEXT NOT NULL,
                    done INTEGER
                )''')
    except sqlite3.DatabaseError:
        logger.exception("Error in creating the table")
    except Exception:
        logger.exception("Unexpected error in creating the table")

    finally:
        if con:
            con.close()

# CRUDE operations
def save_task(task_list: list[tuple]) -> bool:
    con = None
    try:
        with _db_connect() as con:
            cur = con.cursor()
            cur.executemany('''
                INSERT INTO task (name, description, date, urgencies, done) 
                VALUES(?, ?, ?, ?, ?)''', task_list)
            return True

    except sqlite3.DatabaseError:
        logger.exception("Error in saving the task")
        return False
    except Exception:
        logger.exception("Unexpected error in saving the task")
        return False
    finally:
        if con:
            con.close()

def delete_task(id: int) -> bool | None:
    con = None    
    try:
        with _db_connect() as con:
            cur = con.cursor()
            cur.execute("DELETE FROM task WHERE id = ?", (id,))

            return True if cur.rowcount > 0 else None

    except sqlite3.DatabaseError:
        logger.exception("Error in deleting the task")
        return False
    except Exception:
        logger.exception("Unexpected error in deleting the task")
        return False
    finally:
        if con:
            con.close() 

def get_tasks(name: str | None = None, urgencies: str | None = None) -> list[dict] | Literal[False]:
    con = None
    try:
        with _db_connect() as con:
            cur = con.cursor()

            query = "SELECT id, name, description, date, urgencies, done FROM task WHERE 1=1"
            params = []

            if name:
                query += " AND name LIKE ?"
                params.append(f"%{name}%")

            if urgencies:
                urgencies_list = urgencies.split(",")
                query_condition_urgency = []

                for urgency in urgencies_list:
                    if urgency.strip():
                        query_condition_urgency.append("urgencies LIKE ?")
                        params.append(f'%"{urgency.strip()}"%')

                if query_condition_urgency:
                    query += " AND (" + " OR ".join(query_condition_urgency) + ")"

            cur.execute(query, tuple(params))
            lines = cur.fetchall()

            tasks = []
            for line in lines:
                try:
                    parsed_urgencies = json.loads(line[4]) if line[4] else []

                except (json.JSONDecodeError, TypeError):
                    parsed_urgencies = []

                tasks.append({
                    "id": line[0],
                    "name": line[1],
                    "description": line[2],
                    "date": line[3],
                    "urgencies": parsed_urgencies,
                    "done": bool(line[5]),
                })

            return tasks

    except sqlite3.DatabaseError:
        logger.exception("Error in getting tasks")
        return False
    except Exception:
        logger.exception("Unexpected error in getting tasks")
        return False
    finally:
        if con:
            con.close()

def toggle_status(id: int) -> bool | None:
    con = None
    try:
        with _db_connect() as con:
            cur = con.cursor()

            cur.execute("SELECT done FROM task WHERE id = ?", (id, ))
            status = cur.fetchone()

            if not status:
                return None

            done = "UPDATE task SET done = 1 WHERE id = ?"
            in_work = "UPDATE task SET done = 0 WHERE id = ?"

            query = done if status[0] == 0 else in_work
          
            cur.execute(query, (id,))
            return True

    except sqlite3.DatabaseError:
        logger.exception("Error in updating the task")
        return False
    except Exception:
        logger.exception("Unexpected error in updating the task")
        return False
    finally:
        if con:
            con.close()

