import random
from datetime import datetime, timedelta

from .conexao import obter_banco
from .validacao import preparar_banco

CATEGORIAS = {
    "Dados": ["Python para Análise de Dados", "SQL Essencial", "Estatística Aplicada",
              "Visualização de Dados", "Introdução ao Machine Learning", "Power BI do Zero"],
    "Programação": ["Java Orientado a Objetos", "JavaScript Moderno", "Git e GitHub na Prática",
                    "Criando APIs REST", "Lógica de Programação", "Estruturas de Dados"],
    "Design": ["Figma para Iniciantes", "Fundamentos de UX", "Design de Interfaces",
               "Teoria das Cores", "Tipografia na Prática", "Prototipação Rápida"],
    "Negócios": ["Gestão de Projetos", "Marketing Digital", "Técnicas de Vendas",
                 "Finanças Pessoais", "Empreendedorismo", "Planejamento Estratégico"],
    "Idiomas": ["Inglês para Iniciantes", "Espanhol Básico", "Inglês para Entrevistas",
                "Conversação em Inglês", "Gramática Essencial", "Inglês Técnico para TI"],
}

TAGS = ["iniciante", "intermediario", "pratico", "certificado", "online", "projetos"]

INSTRUTORES = [
    {"nome": "Ana Lima", "email": "ana@aprendamais.com"},
    {"nome": "Bruno Souza", "email": "bruno@aprendamais.com"},
    {"nome": "Carla Mendes", "email": "carla@aprendamais.com"},
]

ALUNOS = [("Gabriel", "gabriel@email.com"), ("Luana", "luana@email.com"),
          ("Marcos", "marcos@email.com"), ("Patrícia", "patricia@email.com"),
          ("Rafael", "rafael@email.com"), ("Sofia", "sofia@email.com"),
          ("Thiago", "thiago@email.com"), ("Vitória", "vitoria@email.com"),
          ("Yuri", "yuri@email.com"), ("Zélia", "zelia@email.com")]


def semear(db):
    preparar_banco(db)

    if db.cursos.count_documents({}) > 0:
        print("A base já tem dados. Nada foi inserido.")
        return

    random.seed(42)

    cursos = []
    for categoria, titulos in CATEGORIAS.items():
        for titulo in titulos:
            modulos = []
            for i in range(1, random.randint(3, 6) + 1):
                modulos.append({"ordem": i, "titulo": f"Módulo {i}",
                                "aulas": [f"Aula {i}.1", f"Aula {i}.2"]})
            cursos.append({
                "titulo": titulo,
                "categoria": categoria,
                "carga_horaria": random.choice([20, 40, 60]),
                "preco": round(random.uniform(50, 400), 2),
                "vagas": random.randint(20, 50),
                "tags": random.sample(TAGS, 3),
                "instrutor": random.choice(INSTRUTORES),
                "modulos": modulos,
                "certificado": random.choice([True, False]),
            })
    db.cursos.insert_many(cursos)

    alunos = []
    for nome, email in ALUNOS:
        alunos.append({"nome": nome, "email": email,
                       "data_cadastro": datetime.now() - timedelta(days=random.randint(30, 365))})
    db.alunos.insert_many(alunos)

    pares = random.sample([(a["_id"], c["_id"]) for a in alunos for c in cursos], 30)
    matriculas = []
    for aluno_id, curso_id in pares:
        progresso = random.choice([0, 25, 50, 75, 100])
        matricula = {"aluno_id": aluno_id, "curso_id": curso_id, "data": datetime.now(),
                     "progresso": progresso, "concluida": progresso == 100}
        if progresso == 100:
            matricula["nota"] = random.randint(1, 5)
        matriculas.append(matricula)
        db.cursos.update_one({"_id": curso_id}, {"$inc": {"vagas": -1}})
    db.matriculas.insert_many(matriculas)

    print(f"Inseridos: {len(cursos)} cursos, {len(alunos)} alunos, {len(matriculas)} matrículas.")


if __name__ == "__main__":
    semear(obter_banco())
