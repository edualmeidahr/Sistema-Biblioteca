class Livro:
    def __init__(self, codigo, titulo, autor, ano, genero="Nao informado", disponivel=True):
        self.codigo = codigo
        self.titulo = titulo
        self.autor = autor
        self.ano = ano
        self.genero = genero
        self.disponivel = disponivel

    def marcar_como_emprestado(self):
        self.disponivel = False

    def marcar_como_disponivel(self):
        self.disponivel = True

    def descricao(self):
        status = "Disponivel" if self.disponivel else "Emprestado"
        return f"{self.codigo} - {self.titulo}, {self.autor} ({self.ano}) - {status}"
