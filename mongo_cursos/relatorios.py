from .conexao import obter_banco

db = obter_banco()


def media_notas_por_curso():
    titulos = {c["_id"]: c["titulo"] for c in db.cursos.find({}, {"titulo": 1})}
    resultado = db.matriculas.aggregate([
        {"$match": {"nota": {"$exists": True}}},
        {"$group": {"_id": "$curso_id", "media": {"$avg": "$nota"}, "avaliacoes": {"$sum": 1}}},
        {"$sort": {"media": -1}},
    ])
    return [(titulos[r["_id"]], round(r["media"], 2), r["avaliacoes"]) for r in resultado]


def cursos_por_categoria():
    resultado = db.cursos.aggregate([
        {"$group": {"_id": "$categoria", "cursos": {"$sum": 1}, "preco_medio": {"$avg": "$preco"}}},
        {"$sort": {"cursos": -1}},
    ])
    return [(r["_id"], r["cursos"], round(r["preco_medio"], 2)) for r in resultado]


def alunos_mais_ativos():
    nomes = {a["_id"]: a["nome"] for a in db.alunos.find({}, {"nome": 1})}
    resultado = db.matriculas.aggregate([
        {"$group": {"_id": "$aluno_id", "matriculas": {"$sum": 1}, "progresso_medio": {"$avg": "$progresso"}}},
        {"$sort": {"matriculas": -1}},
        {"$limit": 5},
    ])
    return [(nomes[r["_id"]], r["matriculas"], round(r["progresso_medio"], 1)) for r in resultado]
