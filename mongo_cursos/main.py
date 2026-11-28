from bson import ObjectId

from . import relatorios, repositorio
from .conexao import obter_banco
from .validacao import preparar_banco


def pedir_aluno_e_curso():
    aluno = repositorio.buscar_aluno_por_email(input("E-mail do aluno: ").strip())
    if aluno is None:
        raise ValueError("Aluno não encontrado.")
    curso_id = ObjectId(input("Id do curso (aparece na busca): ").strip())
    return aluno["_id"], curso_id


def pedir_matricula():
    aluno_id, curso_id = pedir_aluno_e_curso()
    matricula = repositorio.buscar_matricula(aluno_id, curso_id)
    if matricula is None:
        raise ValueError("Esse aluno não está matriculado nesse curso.")
    return matricula["_id"]


def buscar():
    categoria = input("Categoria (Enter = todas): ").strip() or None
    preco = input("Preço máximo (Enter = sem limite): ").strip()
    tag = input("Tag (Enter = qualquer): ").strip() or None
    preco_max = float(preco) if preco else None
    cursos = repositorio.buscar_cursos(categoria, preco_max, tag)
    for c in cursos:
        print(f"{c['_id']} | {c['titulo']} | {c['categoria']} | R$ {c['preco']:.2f} | vagas: {c['vagas']}")
    print(len(cursos), "curso(s) encontrado(s).")


def relatorios_menu():
    print("\n1) Média das notas por curso")
    for titulo, media, qtd in relatorios.media_notas_por_curso():
        print(f"  {titulo}: {media} ({qtd} avaliações)")
    print("\n2) Cursos e preço médio por categoria")
    for categoria, qtd, preco in relatorios.cursos_por_categoria():
        print(f"  {categoria}: {qtd} cursos, preço médio R$ {preco}")
    print("\n3) Alunos mais ativos")
    for nome, qtd, progresso in relatorios.alunos_mais_ativos():
        print(f"  {nome}: {qtd} matrículas, progresso médio {progresso}%")


def main():
    preparar_banco(obter_banco())
    while True:
        print("\n1 - Buscar cursos\n2 - Matricular aluno\n3 - Atualizar progresso")
        print("4 - Avaliar curso\n5 - Relatórios\n6 - Listar alunos\n0 - Sair")
        opcao = input("Opção: ").strip()
        try:
            if opcao == "1":
                buscar()
            elif opcao == "2":
                aluno_id, curso_id = pedir_aluno_e_curso()
                repositorio.matricular(aluno_id, curso_id)
                print("Matrícula realizada!")
            elif opcao == "3":
                repositorio.atualizar_progresso(pedir_matricula(), int(input("Progresso (0-100): ")))
                print("Progresso atualizado!")
            elif opcao == "4":
                repositorio.avaliar(pedir_matricula(), int(input("Nota (1-5): ")))
                print("Avaliação registrada!")
            elif opcao == "5":
                relatorios_menu()
            elif opcao == "6":
                for a in repositorio.listar_alunos():
                    print(f"{a['nome']} <{a['email']}>")
            elif opcao == "0":
                break
            else:
                print("Opção inválida.")
        except Exception as erro:
            print("Erro:", erro)


if __name__ == "__main__":
    main()
