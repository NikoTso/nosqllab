from pymongo.errors import CollectionInvalid, WriteError

from .conexao import obter_banco

VALIDADOR = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["titulo", "categoria", "preco", "vagas", "modulos"],
        "properties": {
            "titulo": {"bsonType": "string"},
            "categoria": {"bsonType": "string"},
            "preco": {"bsonType": ["double", "int"], "minimum": 0},
            "vagas": {"bsonType": "int", "minimum": 0},
            "modulos": {"bsonType": "array"},
        },
    }
}


def preparar_banco(db):
    try:
        db.create_collection("cursos", validator=VALIDADOR)
    except CollectionInvalid:
        pass

    db.cursos.create_index("titulo", unique=True)
    db.alunos.create_index("email", unique=True)
    db.matriculas.create_index([("aluno_id", 1), ("curso_id", 1)], unique=True)


def demonstrar_preco_negativo(db):
    preparar_banco(db)
    curso = {"titulo": "Curso Inválido", "categoria": "Teste",
             "preco": -10, "vagas": 5, "modulos": []}
    try:
        db.cursos.insert_one(curso)
        print("ERRO: o curso com preço negativo foi aceito!")
    except WriteError as erro:
        print("Curso com preço negativo REJEITADO:")
        print(erro.details.get("errmsg"))


if __name__ == "__main__":
    demonstrar_preco_negativo(obter_banco())
