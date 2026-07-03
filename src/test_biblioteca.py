import unittest

from biblioteca import Biblioteca
from livro import Livro
from usuario import Usuario
from excecoes import (
    CadastroDuplicadoError,
    EmprestimoNaoEncontradoError,
    LivroIndisponivelError,
    LivroNaoEncontradoError,
    UsuarioInativoError,
)


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        self.biblioteca = Biblioteca("Biblioteca CEFET")
        self.biblioteca.adicionar_livro(Livro("L001", "1984", "George Orwell", 1949))
        self.biblioteca.adicionar_livro(
            Livro("L002", "Dom Casmurro", "Machado de Assis", 1899)
        )
        self.biblioteca.cadastrar_usuario(Usuario("U001", "Ana Souza", "ana@email.com"))
        self.biblioteca.cadastrar_usuario(Usuario("U002", "Bruno Lima", "bruno@email.com"))

    # Casos validos (caminho feliz)

    def test_livro_cadastrado_aparece_na_listagem(self):
        livros = self.biblioteca.listar_livros()
        codigos = [livro.codigo for livro in livros]
        self.assertEqual(len(livros), 2)
        self.assertIn("L001", codigos)

    def test_emprestimo_deixa_livro_indisponivel(self):
        self.biblioteca.emprestar_livro("L001", "U001")
        livros = self.biblioteca.buscar_livros_por_titulo("1984")
        self.assertFalse(livros[0].disponivel)

    def test_devolucao_deixa_livro_disponivel_novamente(self):
        self.biblioteca.emprestar_livro("L001", "U001")
        self.biblioteca.devolver_livro("L001")
        livros = self.biblioteca.buscar_livros_por_titulo("1984")
        self.assertTrue(livros[0].disponivel)

    def test_emprestimo_ativo_e_listado(self):
        self.biblioteca.emprestar_livro("L001", "U001")
        ativos = self.biblioteca.listar_emprestimos_ativos()
        self.assertEqual(len(ativos), 1)

    # Casos de erro (exceptions da Parte 1)

    def test_emprestar_livro_indisponivel_lanca_excecao(self):
        self.biblioteca.emprestar_livro("L001", "U001")
        with self.assertRaises(LivroIndisponivelError):
            self.biblioteca.emprestar_livro("L001", "U002")

    def test_emprestar_para_usuario_inativo_lanca_excecao(self):
        usuario = self.biblioteca._buscar_usuario_por_matricula("U001")
        usuario.desativar()
        with self.assertRaises(UsuarioInativoError):
            self.biblioteca.emprestar_livro("L001", "U001")

    def test_cadastrar_livro_duplicado_lanca_excecao(self):
        with self.assertRaises(CadastroDuplicadoError):
            self.biblioteca.adicionar_livro(Livro("L001", "Repetido", "Autor", 2000))

    def test_emprestar_livro_inexistente_lanca_excecao(self):
        with self.assertRaises(LivroNaoEncontradoError):
            self.biblioteca.emprestar_livro("L999", "U001")

    def test_devolver_livro_sem_emprestimo_lanca_excecao(self):
        with self.assertRaises(EmprestimoNaoEncontradoError):
            self.biblioteca.devolver_livro("L002")


if __name__ == "__main__":
    unittest.main()
