import os

import pandas as pd

from emprestimo import Emprestimo
from excecoes import (
    ArquivoCsvInvalidoError,
    ArquivoCsvNaoEncontradoError,
    ArquivoCsvVazioError,
    CadastroDuplicadoError,
    ColunasObrigatoriasAusentesError,
    EmprestimoNaoEncontradoError,
    LivroIndisponivelError,
    LivroNaoEncontradoError,
    UsuarioInativoError,
    UsuarioNaoEncontradoError,
)
from livro import Livro

COLUNAS_OBRIGATORIAS_CSV = ("codigo", "titulo", "autor", "ano", "genero", "disponivel")


class Biblioteca:
    def __init__(self, nome):
        self.nome = nome
        self.livros = []
        self.usuarios = []
        self.emprestimos = []

    def adicionar_livro(self, livro, silencioso=False):
        if self._buscar_livro_por_codigo(livro.codigo) is not None:
            raise CadastroDuplicadoError(
                f"Ja existe um livro com o codigo {livro.codigo}."
            )

        self.livros.append(livro)
        if not silencioso:
            print(f"Livro cadastrado com sucesso: {livro.titulo}.")
        return livro

    def cadastrar_usuario(self, usuario):
        if self._buscar_usuario_por_matricula(usuario.matricula) is not None:
            raise CadastroDuplicadoError(
                f"Ja existe um usuario com a matricula {usuario.matricula}."
            )

        self.usuarios.append(usuario)
        print(f"Usuario cadastrado com sucesso: {usuario.nome}.")
        return usuario

    def buscar_livros_por_titulo(self, titulo):
        titulo = titulo.lower()
        encontrados = [livro for livro in self.livros if titulo in livro.titulo.lower()]
        self._mostrar_resultado_busca(encontrados, "titulo")
        return encontrados

    def buscar_livros_por_autor(self, autor):
        autor = autor.lower()
        encontrados = [livro for livro in self.livros if autor in livro.autor.lower()]
        self._mostrar_resultado_busca(encontrados, "autor")
        return encontrados

    def listar_livros(self):
        print("\nLivros cadastrados:")
        if not self.livros:
            print("Nenhum livro cadastrado.")
            return []

        for livro in self.livros:
            print(livro.descricao())

        return self.livros

    def listar_livros_disponiveis(self):
        print("\nLivros disponiveis:")
        disponiveis = [livro for livro in self.livros if livro.disponivel]
        if not disponiveis:
            print("Nenhum livro disponivel.")
            return []

        for livro in disponiveis:
            print(livro.descricao())

        return disponiveis

    def emprestar_livro(self, codigo_livro, matricula):
        livro = self._buscar_livro_por_codigo(codigo_livro)
        usuario = self._buscar_usuario_por_matricula(matricula)

        if livro is None:
            raise LivroNaoEncontradoError(
                f"Livro {codigo_livro} nao encontrado."
            )

        if usuario is None:
            raise UsuarioNaoEncontradoError(
                f"Usuario {matricula} nao encontrado."
            )

        if not livro.disponivel:
            raise LivroIndisponivelError(
                f"O livro '{livro.titulo}' nao esta disponivel."
            )

        if not usuario.ativo:
            raise UsuarioInativoError(
                f"O usuario {usuario.nome} esta inativo."
            )

        emprestimo = Emprestimo(livro, usuario, "31/05/2026")
        self.emprestimos.append(emprestimo)
        livro.marcar_como_emprestado()
        print(f"Emprestimo realizado: '{livro.titulo}' para {usuario.nome}.")
        return emprestimo

    def devolver_livro(self, codigo_livro):
        livro = self._buscar_livro_por_codigo(codigo_livro)

        if livro is None:
            raise LivroNaoEncontradoError(
                f"Livro {codigo_livro} nao encontrado."
            )

        emprestimo = self._buscar_emprestimo_ativo_por_livro(codigo_livro)
        if emprestimo is None:
            raise EmprestimoNaoEncontradoError(
                f"O livro '{livro.titulo}' nao possui emprestimo ativo."
            )

        emprestimo.registrar_devolucao("31/05/2026")
        livro.marcar_como_disponivel()
        print(f"Devolucao registrada: '{livro.titulo}' voltou a ficar disponivel.")
        return emprestimo

    def carregar_livros_de_csv(self, caminho_arquivo, limpar_acervo=False):
        if not os.path.isfile(caminho_arquivo):
            raise ArquivoCsvNaoEncontradoError(
                f"Arquivo nao encontrado: {caminho_arquivo}"
            )

        if os.path.getsize(caminho_arquivo) == 0:
            raise ArquivoCsvVazioError("O arquivo CSV esta vazio.")

        if limpar_acervo:
            self.livros = []

        livros_carregados = 0
        linhas_ignoradas = 0
        erros_linha = []

        try:
            dataframe = pd.read_csv(
                caminho_arquivo,
                dtype=str,
                keep_default_na=False,
            )
        except pd.errors.EmptyDataError as erro:
            raise ArquivoCsvVazioError("O arquivo CSV esta vazio.") from erro
        except (pd.errors.ParserError, UnicodeDecodeError) as erro:
            raise ArquivoCsvInvalidoError(
                "O arquivo CSV nao possui um formato valido."
            ) from erro

        if len(dataframe.columns) == 0:
            raise ArquivoCsvInvalidoError(
                "O arquivo CSV nao possui cabecalho valido."
            )

        dataframe.columns = [
            coluna.strip().lower() if isinstance(coluna, str) else coluna
            for coluna in dataframe.columns
        ]

        faltando = set(COLUNAS_OBRIGATORIAS_CSV) - set(dataframe.columns)
        if faltando:
            raise ColunasObrigatoriasAusentesError(
                "Colunas obrigatorias ausentes: " + ", ".join(sorted(faltando))
            )

        dataframe = dataframe.loc[:, list(COLUNAS_OBRIGATORIAS_CSV)].copy()
        dataframe["_numero_linha_csv"] = range(2, len(dataframe) + 2)

        for coluna in COLUNAS_OBRIGATORIAS_CSV:
            dataframe[coluna] = dataframe[coluna].map(
                lambda valor: valor.strip() if isinstance(valor, str) else valor
            )

        dataframe = dataframe[
            dataframe.apply(
                lambda linha: any(
                    str(valor).strip() for valor in linha[list(COLUNAS_OBRIGATORIAS_CSV)]
                ),
                axis=1,
            )
        ].copy()

        for _, linha in dataframe.iterrows():
            try:
                livro = self._criar_livro_a_partir_de_linha_csv(linha.to_dict())
                self.adicionar_livro(livro, silencioso=True)
                livros_carregados += 1
            except CadastroDuplicadoError:
                linhas_ignoradas += 1
            except ValueError as erro:
                linhas_ignoradas += 1
                erros_linha.append(f"Linha {linha['_numero_linha_csv']}: {erro}")

        if livros_carregados == 0 and linhas_ignoradas == 0:
            raise ArquivoCsvVazioError(
                "O arquivo CSV nao possui registros de livros validos."
            )

        return {
            "carregados": livros_carregados,
            "ignorados": linhas_ignoradas,
            "erros": erros_linha,
            "total_no_acervo": len(self.livros),
        }

    def livros_para_lista_dict(self):
        return [
            {
                "codigo": livro.codigo,
                "titulo": livro.titulo,
                "autor": livro.autor,
                "ano": livro.ano,
                "genero": livro.genero,
                "disponivel": "sim" if livro.disponivel else "nao",
            }
            for livro in self.livros
        ]

    def listar_emprestimos_ativos(self):
        print("\nEmprestimos ativos:")
        ativos = [emprestimo for emprestimo in self.emprestimos if emprestimo.ativo]
        if not ativos:
            print("Nenhum emprestimo ativo.")
            return []

        for emprestimo in ativos:
            print(emprestimo.resumo())

        return ativos

    def _buscar_livro_por_codigo(self, codigo):
        for livro in self.livros:
            if livro.codigo == codigo:
                return livro
        return None

    def _buscar_usuario_por_matricula(self, matricula):
        for usuario in self.usuarios:
            if usuario.matricula == matricula:
                return usuario
        return None

    def _buscar_emprestimo_ativo_por_livro(self, codigo_livro):
        for emprestimo in self.emprestimos:
            if emprestimo.livro.codigo == codigo_livro and emprestimo.ativo:
                return emprestimo
        return None

    def _mostrar_resultado_busca(self, livros, tipo_busca):
        print(f"\nResultado da busca por {tipo_busca}:")
        if not livros:
            print("Nenhum livro encontrado.")
            return

        for livro in livros:
            print(livro.descricao())

    def _criar_livro_a_partir_de_linha_csv(self, linha):
        linha_normalizada = {
            str(chave).strip().lower(): (
                str(valor).strip() if valor is not None else ""
            )
            for chave, valor in linha.items()
            if chave
        }

        codigo = linha_normalizada["codigo"]
        titulo = linha_normalizada["titulo"]
        autor = linha_normalizada["autor"]
        genero = linha_normalizada["genero"]

        if not codigo or not titulo or not autor:
            raise ValueError("codigo, titulo e autor sao obrigatorios.")

        try:
            ano = int(linha_normalizada["ano"])
        except ValueError as erro:
            raise ValueError(f"ano invalido: {linha_normalizada['ano']}.") from erro

        disponivel = self._interpretar_disponivel_csv(linha_normalizada["disponivel"])

        return Livro(
            codigo=codigo,
            titulo=titulo,
            autor=autor,
            ano=ano,
            genero=genero or "Nao informado",
            disponivel=disponivel,
        )

    def _interpretar_disponivel_csv(self, valor):
        valor_normalizado = valor.strip().lower()

        if valor_normalizado in {"sim", "s", "true", "1", "yes"}:
            return True

        if valor_normalizado in {"nao", "não", "n", "false", "0", "no"}:
            return False

        raise ValueError(f"valor de disponivel invalido: {valor}.")
