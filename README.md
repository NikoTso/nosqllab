# Aprenda+ — catálogo de cursos em MongoDB

Projeto da Atividade 02 (NoSQL). O repositório é `nosqllab/` e o código fica no pacote `mongo_cursos/`.

## Como executar

Requisitos: Python 3.10+ e um MongoDB (local ou MongoDB Atlas).

```bash
git clone <link-do-repositorio>
cd nosqllab
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

O programa lê as variáveis `MONGO_URI` e `MONGO_DB`. Se não forem definidas, usa
`mongodb://localhost:27017` e o banco `aprendamais`. Para usar o Atlas:

```bash
# Linux/Mac
export MONGO_URI="mongodb+srv://USUARIO:SENHA@cluster.mongodb.net/"
export MONGO_DB="aprendamais"
# Windows (PowerShell)
$env:MONGO_URI="mongodb+srv://USUARIO:SENHA@cluster.mongodb.net/"
$env:MONGO_DB="aprendamais"
```

Depois, na pasta `nosqllab/`:

```bash
python -m mongo_cursos.validacao   # mostra a rejeição de um curso com preço negativo
python -m mongo_cursos.seed        # popula a base (pode rodar duas vezes sem duplicar)
python -m mongo_cursos.main        # menu de terminal
```

## Arquivos

- `conexao.py`: `obter_banco()`, lê `MONGO_URI` e `MONGO_DB` e cria o `MongoClient`.
- `validacao.py`: validação da coleção `cursos`, índices únicos e demonstração do preço negativo.
- `seed.py`: 30 cursos em 5 categorias, 10 alunos e 30 matrículas (`insert_many`).
- `repositorio.py`: `buscar_cursos`, `adicionar_modulo`, `atualizar_progresso`, `remover_aluno` (e `matricular`, `avaliar`).
- `relatorios.py`: os três relatórios.
- `main.py`: menu de terminal.

## Modelagem: embutir × referenciar

São três coleções: `cursos`, `alunos` e `matriculas`.

- **Módulos e instrutor embutidos no curso.** A página do curso sempre mostra módulos e
  instrutor junto com o curso, então um único documento evita os 7 joins do modelo antigo.
  O tamanho é pequeno e limitado (de 3 a 20 módulos com poucas aulas), muito abaixo do limite
  de 16 MB por documento. Como o esquema é flexível, cada curso pode ter uma quantidade
  diferente de módulos e campos opcionais, sem migração.
- **Matrículas em coleção própria**, com `aluno_id` e `curso_id`. O número de matrículas por
  curso pode crescer sem limite, o que ameaçaria os 16 MB. Além disso, elas são consultadas
  por aluno e por curso, e mudam com frequência (progresso e nota).
- **Alunos em coleção própria**, pois muitas matrículas referenciam o mesmo aluno.

## Regras de negócio

- E-mail do aluno único: índice único em `email`.
- Aluno não se matricula duas vezes no mesmo curso: `matricular` verifica, e há um índice
  único em `(aluno_id, curso_id)`.
- Curso sem vagas não aceita matrícula: `matricular` verifica `vagas` e desconta 1 vaga.
- `atualizar_progresso` aceita de 0 a 100 e marca `concluida: true` ao chegar a 100.
- `avaliar` aceita nota de 1 a 5, só para matrícula concluída.
- `remover_aluno` apaga o aluno e as matrículas dele.

## Validação

A coleção `cursos` exige `titulo`, `categoria`, `preco >= 0`, `vagas >= 0` e `modulos` como
array. O comando `python -m mongo_cursos.validacao` tenta inserir um curso com `preco = -10` e
mostra que o MongoDB o rejeita.

## Relatórios (opção 5 do menu)

O enunciado pede três relatórios sem defini-los. Foram feitos:

1. Média das notas por curso.
2. Quantidade de cursos e preço médio por categoria.
3. Alunos com mais matrículas e progresso médio.

## Pergunta: quando embutir as matrículas no documento do curso seria um erro?

Seria um erro quando o número de matrículas pode crescer muito, como em uma plataforma de
cursos que cresceu rápido. O array só aumentaria e o documento do curso poderia chegar ao
limite de 16 MB. Toda leitura da página do curso carregaria também milhares de matrículas que
não são exibidas. Também seria ruim porque:

- as matrículas mudam com frequência (progresso, nota), e cada mudança reescreveria o
  documento do curso;
- precisamos consultar as matrículas por aluno ("meus cursos") e em relatórios, o que é difícil
  quando elas ficam dentro de cada curso;
- não dá para garantir com índice único que o mesmo aluno não se matricule duas vezes.

Embutir só faria sentido com poucas matrículas, em quantidade limitada e sempre lidas junto
com o curso.

## Referências

- MONGODB INC. *MongoDB PyMongo Documentation*. Acesso em: 21 nov. 2026.
- SADALAGE, Pramod J.; FOWLER, Martin. *NoSQL Essencial*. São Paulo: Novatec, 2013.
