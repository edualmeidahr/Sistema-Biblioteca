class Emprestimo:
    def __init__(self, livro, usuario, data_emprestimo):
        self.livro = livro
        self.usuario = usuario
        self.data_emprestimo = data_emprestimo
        self.data_devolucao = None
        self.ativo = True

    def registrar_devolucao(self, data_devolucao):
        self.data_devolucao = data_devolucao
        self.ativo = False

    def resumo(self):
        if self.ativo:
            status = "Ativo"
        else:
            status = f"Devolvido em {self.data_devolucao}"

        return (
            f"Livro: {self.livro.titulo} | Usuario: {self.usuario.nome} | "
            f"Emprestimo: {self.data_emprestimo} | Status: {status}"
        )
