import sqlite3
import json

def create_tabel() -> None:
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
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
            
    except Exception as erro:
        print("Erro ao criar tabela: ", erro)
    finally:
        if con:
            con.close()

def salvar_tarefas(lista: list[tuple]) -> bool:
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
            cur = con.cursor()
            cur.executemany('''
                INSERT INTO tarefa (nome, descricao, data, tags, concluida) 
                VALUES(?, ?, ?, ?, ?)''', lista)
            return True
            
    except Exception as erro:
        print("Erro ao salvar no banco de dados: ", erro)
        return False
    finally:
        if con:
            con.close()
            
def excluir_tarefa(ID: int) -> bool:
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
            cur = con.cursor()
            cur.execute("DELETE FROM tarefa WHERE id = ?", (ID,))
            return True

    except Exception as erro:
        print("Erro ao excluir tarefa no banco de dados: ", erro)
        return False
    finally:
        if con:
            con.close()

def pesquisar_tarefas(nome: str, tags: str) -> list[tuple]:
    pass # Vai ser implementada nos próximos passos

def buscar_todas_tarefas() -> list[dict]:
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
            cur = con.cursor()

            # cur.execute("SELECT id, nome, descricao, data, tags, concluida FROM tarefa")
            cur.execute("SELECT id, nome, descricao, data, tags, concluida FROM tarefa")
            linhas = cur.fetchall()

            tarefas = []
            for linha in linhas:
                try:
                    tags_lista = json.loads(linha[4]) if linha[4] else []
                except:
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

    except Exception as erro:
        print("Erro ao buscar tarefas: ", erro)
        return []
    finally:
        if con:
            con.close()


def testing():
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM tarefa")
            print(cur.fetchall())
            
            
    except Exception as erro:
        print("Erro ao buscar tarefa no banco de dados: ", erro)
    
    finally:
        if con:
            con.close()

tarefas = [
    ("compras", "comprar a comida do gato", "2026/10/3", "['b']", 1),
    ("cozinhar", "fazer um bolo de chocolate", "2026/11/25", "['a', 'b']", 1),
    ("sair", "tomar um açaí na praça", "2027/01/01", "['a', 'c']", 0)
]

#create_tabel()
#salvar_tarefas(tarefas)
#excluir_tarefa(1)
#print(buscar_todas_tarefas(), '\n\n')
#testing()

