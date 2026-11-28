from datetime import datetime

from .conexao import obter_banco

db = obter_banco()


def buscar_cursos(categoria=None, preco_max=None, tag=None):
    filtro = {}
    if categoria:
        filtro["categoria"] = categoria
    if preco_max is not None:
        filtro["preco"] = {"$lte": preco_max}
    if tag:
        filtro["tags"] = tag
    return list(db.cursos.find(filtro, {"modulos": 0}))


def adicionar_modulo(curso_id, modulo):
    db.cursos.update_one({"_id": curso_id}, {"$push": {"modulos": modulo}})


def atualizar_progresso(matricula_id, progresso):
    if progresso < 0 or progresso > 100:
        raise ValueError("O progresso deve estar entre 0 e 100.")
    db.matriculas.update_one({"_id": matricula_id},
                             {"$set": {"progresso": progresso, "concluida": progresso == 100}})


def remover_aluno(aluno_id):
    db.matriculas.delete_many({"aluno_id": aluno_id})
    db.alunos.delete_one({"_id": aluno_id})


def matricular(aluno_id, curso_id):
    curso = db.cursos.find_one({"_id": curso_id})
    if curso is None:
        raise ValueError("Curso não encontrado.")
    if curso["vagas"] <= 0:
        raise ValueError("Curso sem vagas.")
    if db.matriculas.find_one({"aluno_id": aluno_id, "curso_id": curso_id}):
        raise ValueError("O aluno já está matriculado neste curso.")

    db.matriculas.insert_one({"aluno_id": aluno_id, "curso_id": curso_id, "data": datetime.now(),
                              "progresso": 0, "concluida": False})
    db.cursos.update_one({"_id": curso_id}, {"$inc": {"vagas": -1}})


def avaliar(matricula_id, nota):
    if nota < 1 or nota > 5:
        raise ValueError("A nota deve estar entre 1 e 5.")
    matricula = db.matriculas.find_one({"_id": matricula_id})
    if matricula is None or not matricula["concluida"]:
        raise ValueError("Só é possível avaliar uma matrícula concluída.")
    db.matriculas.update_one({"_id": matricula_id}, {"$set": {"nota": nota}})


def buscar_aluno_por_email(email):
    return db.alunos.find_one({"email": email})


def buscar_matricula(aluno_id, curso_id):
    return db.matriculas.find_one({"aluno_id": aluno_id, "curso_id": curso_id})


def listar_alunos():
    return list(db.alunos.find())
