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


def excluir_tarefa(ID: int) -> bool | None:
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
            cur = con.cursor()
            cur.execute("DELETE FROM tarefa WHERE id = ?", (ID,))

            return True if cur.rowcount > 0 else None

    except Exception as erro:
        print("Erro ao excluir tarefa no banco de dados: ", erro)
        return False
    finally:
        if con:
            con.close()


def buscar_tarefas(nome: str = None, tags: str = None) -> list[dict]:
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
            cur = con.cursor()

            querry = "SELECT id, nome, descricao, data, tags, concluida FROM tarefa WHERE 1=1"
            params = []

            if nome:
                querry += " AND nome LIKE ?"
                params.append(f"%{nome}%")

            if tags:
                lista_tags = tags.split(",")
                condicoes_tags = []

                for t in lista_tags:
                    if t.strip():
                        condicoes_tags.append("tags LIKE ?")
                        params.append(f'%"{t.strip()}"%')

                if condicoes_tags:
                    querry += " AND (" + " OR ".join(condicoes_tags) + ")"

            cur.execute(querry, tuple(params))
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


def alterar_estado_tarefa(ID: int) -> bool | None:
    con = None
    try:
        with sqlite3.connect('tarefas.db') as con:
            cur = con.cursor()

            cur.execute("SELECT concluida FROM tarefa WHERE id = ?", (ID, ))
            estado = cur.fetchone()

            if not estado:
                return None

            para_completa = "UPDATE tarefa SET concluida = 1 WHERE id = ?"
            para_incompleta = "UPDATE tarefa SET concluida = 0 WHERE id = ?"

            querry = para_completa if estado[0] == 0 else para_incompleta
          
            cur.execute(querry, (ID,))
            return True

    except Exception as erro:
        print("Erro ao atualizar tarefa no banco de dados: ", erro)
        return False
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

#testing()