from biblioteca import Biblioteca
from livro import Livro
from usuario import Usuario
from excecoes import BibliotecaError


def demonstrar_sistema():
    biblioteca = Biblioteca("Biblioteca CEFET")

    livro1 = Livro("L001", "Dom Casmurro", "Machado de Assis", 1899)
    livro2 = Livro("L002", "1984", "George Orwell", 1949)
    livro3 = Livro("L003", "Python Fluente", "Luciano Ramalho", 2015)

    usuario1 = Usuario("U001", "Ana Souza", "ana@email.com")
    usuario2 = Usuario("U002", "Bruno Lima", "bruno@email.com")

    print(f"Sistema iniciado: {biblioteca.nome}\n")

    biblioteca.adicionar_livro(livro1)
    biblioteca.adicionar_livro(livro2)
    biblioteca.adicionar_livro(livro3)

    biblioteca.cadastrar_usuario(usuario1)
    biblioteca.cadastrar_usuario(usuario2)

    biblioteca.listar_livros()
    biblioteca.buscar_livros_por_autor("Machado")
    biblioteca.listar_livros_disponiveis()

    print("\nEmprestimo valido:")
    try:
        biblioteca.emprestar_livro("L001", "U001")
    except BibliotecaError as erro:
        print(f"Operacao recusada: {erro}")

    print("\nTentativa de emprestar o mesmo livro novamente:")
    try:
        biblioteca.emprestar_livro("L001", "U002")
    except BibliotecaError as erro:
        print(f"Operacao recusada: {erro}")

    print("\nTentativa de cadastrar um livro com codigo repetido:")
    try:
        biblioteca.adicionar_livro(Livro("L001", "Outro Livro", "Outro Autor", 2020))
    except BibliotecaError as erro:
        print(f"Operacao recusada: {erro}")

    print("\nTentativa de devolver um livro que nao foi emprestado:")
    try:
        biblioteca.devolver_livro("L002")
    except BibliotecaError as erro:
        print(f"Operacao recusada: {erro}")

    biblioteca.listar_emprestimos_ativos()

    print("\nDevolucao do livro:")
    try:
        biblioteca.devolver_livro("L001")
    except BibliotecaError as erro:
        print(f"Operacao recusada: {erro}")

    biblioteca.listar_livros_disponiveis()
    biblioteca.listar_emprestimos_ativos()

    print("\nPrograma encerrado normalmente, mesmo apos os erros tratados.")


if __name__ == "__main__":
    demonstrar_sistema()
