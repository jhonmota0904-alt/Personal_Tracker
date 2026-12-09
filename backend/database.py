import sqlite3
import json
from pathlib import Path
from typing import Literal
from backend.paths import DB_PATH
from backend.services.logger import criar_logger

# Instnciando o logger
logger = criar_logger(Path(__file__).stem)

# Conexão com banco de dados
def _conectar() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

# Criação de tabela
def create_tabel() -> None:
    con = None
    try:
        with _conectar() as con:
            cur = con.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS tarefa(
                    id INTEGER PRIMARY KEY NOT NULL,
                    nome TEXT NOT NULL,
                    descricao TEXT,
                    data TEXT NOT NULL,
                    tags TEXT,
                    concluida INTEGER
                )''')
    except sqlite3.DatabaseError:
        logger.exception("Erro ao criar tabela")
    except Exception:
        logger.exception("Erro inesperado")

    finally:
        if con:
            con.close()

# OPERAÇÕES CRUDE
def salvar_tarefas(lista: list[tuple]) -> bool:
    con = None
    try:
        with _conectar() as con:
            cur = con.cursor()
            cur.executemany('''
                INSERT INTO tarefa (nome, descricao, data, tags, concluida) 
                VALUES(?, ?, ?, ?, ?)''', lista)
            return True

    except sqlite3.DatabaseError:
        logger.exception("Erro ao salvar")
        return False
    except Exception:
        logger.exception("Erro inesperado")
        return False
    finally:
        if con:
            con.close()

def excluir_tarefa(ID: int) -> bool | None:
    con = None    
    try:
        with _conectar() as con:
            cur = con.cursor()
            cur.execute("DELETE FROM tarefa WHERE id = ?", (ID,))

            return True if cur.rowcount > 0 else None

    except sqlite3.DatabaseError:
        logger.exception("Erro ao deletar")
        return False
    except Exception:
        logger.exception("Erro inesperado")
        return False
    finally:
        if con:
            con.close() 

def buscar_tarefas(nome: str | None = None, tags: str | None = None) -> list[dict] | Literal[False]:
    con = None
    try:
        with _conectar() as con:
            cur = con.cursor()

            query = "SELECT id, nome, descricao, data, tags, concluida FROM tarefa WHERE 1=1"
            params = []

            if nome:
                query += " AND nome LIKE ?"
                params.append(f"%{nome}%")

            if tags:
                lista_tags = tags.split(",")
                condicoes_tags = []

                for t in lista_tags:
                    if t.strip():
                        condicoes_tags.append("tags LIKE ?")
                        params.append(f'%"{t.strip()}"%')

                if condicoes_tags:
                    query += " AND (" + " OR ".join(condicoes_tags) + ")"

            cur.execute(query, tuple(params))
            linhas = cur.fetchall()

            tarefas = []
            for linha in linhas:
                try:
                    tags_lista = json.loads(linha[4]) if linha[4] else []

                except (json.JSONDecodeError, TypeError):
                    tags_lista = []

                tarefas.append({
                    "id": linha[0],
                    "nome": linha[1],
                    "descricao": linha[2],
                    "data": linha[3],
                    "tags": tags_lista,
                    "concluida": bool(linha[5]),
                })

            return tarefas

    except sqlite3.DatabaseError:
        logger.exception("Erro ao buscar")
        return False
    except Exception:
        logger.exception("Erro inesperado")
        return False
    finally:
        if con:
            con.close()

def alterar_estado_tarefa(ID: int) -> bool | None:
    con = None
    try:
        with _conectar() as con:
            cur = con.cursor()

            cur.execute("SELECT concluida FROM tarefa WHERE id = ?", (ID, ))
            estado = cur.fetchone()

            if not estado:
                return None

            para_completa = "UPDATE tarefa SET concluida = 1 WHERE id = ?"
            para_incompleta = "UPDATE tarefa SET concluida = 0 WHERE id = ?"

            query = para_completa if estado[0] == 0 else para_incompleta
          
            cur.execute(query, (ID,))
            return True

    except sqlite3.DatabaseError:
        logger.exception("Erro ao atualizar")
        return False
    except Exception:
        logger.exception("Erro inesperado")
        return False
    finally:
        if con:
            con.close()

