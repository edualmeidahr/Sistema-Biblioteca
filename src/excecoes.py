class BibliotecaError(Exception):
    """Erro base do sistema de biblioteca."""


class CadastroDuplicadoError(BibliotecaError):
    """Tentativa de cadastrar um livro ou usuario que ja existe."""


class LivroNaoEncontradoError(BibliotecaError):
    """Nenhum livro foi encontrado para o codigo informado."""


class UsuarioNaoEncontradoError(BibliotecaError):
    """Nenhum usuario foi encontrado para a matricula informada."""


class LivroIndisponivelError(BibliotecaError):
    """O livro ja esta emprestado e nao pode ser emprestado novamente."""


class UsuarioInativoError(BibliotecaError):
    """O usuario esta inativo e nao pode pegar livros emprestados."""


class EmprestimoNaoEncontradoError(BibliotecaError):
    """O livro nao possui um emprestimo ativo para ser devolvido."""


class ArquivoCsvError(BibliotecaError):
    """Erro ao ler ou validar um arquivo CSV de livros."""


class ArquivoCsvNaoEncontradoError(ArquivoCsvError):
    """O arquivo CSV informado nao foi encontrado."""


class ArquivoCsvVazioError(ArquivoCsvError):
    """O arquivo CSV esta vazio ou nao possui registros."""


class ColunasObrigatoriasAusentesError(ArquivoCsvError):
    """O arquivo CSV nao possui todas as colunas obrigatorias."""


class ArquivoCsvInvalidoError(ArquivoCsvError):
    """O arquivo CSV nao possui um formato valido."""
