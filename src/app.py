import os
from datetime import date

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from biblioteca import Biblioteca
from excecoes import ArquivoCsvError, CadastroDuplicadoError
from livro import Livro

DIRETORIO_SRC = os.path.dirname(os.path.abspath(__file__))
DIRETORIO_PROJETO = os.path.dirname(DIRETORIO_SRC)
DIRETORIO_DATA = os.path.join(DIRETORIO_PROJETO, "data")
ARQUIVOS_EXEMPLO = {
    "livros_exemplo.csv": os.path.join(DIRETORIO_DATA, "livros_exemplo.csv"),
    "livros_exemplo_grande.csv": os.path.join(
        DIRETORIO_DATA, "livros_exemplo_grande.csv"
    ),
}


def inicializar_sessao():
    if "biblioteca" not in st.session_state:
        st.session_state.biblioteca = Biblioteca("Biblioteca CEFET")
    if "arquivo_carregado" not in st.session_state:
        st.session_state.arquivo_carregado = None


def carregar_csv(caminho_arquivo, nome_arquivo, limpar_acervo=True):
    resultado = st.session_state.biblioteca.carregar_livros_de_csv(
        caminho_arquivo, limpar_acervo=limpar_acervo
    )
    st.session_state.arquivo_carregado = nome_arquivo
    return resultado


def livros_para_dataframe(biblioteca):
    if not biblioteca.livros:
        return pd.DataFrame(
            columns=["codigo", "titulo", "autor", "ano", "genero", "disponivel"]
        )

    return pd.DataFrame(biblioteca.livros_para_lista_dict())


def aplicar_filtros(df, titulo, autor, generos, disponibilidade, ano_min, ano_max):
    filtrado = df.copy()

    if titulo:
        filtrado = filtrado[
            filtrado["titulo"].str.contains(titulo, case=False, na=False)
        ]

    if autor:
        filtrado = filtrado[
            filtrado["autor"].str.contains(autor, case=False, na=False)
        ]

    if generos:
        filtrado = filtrado[filtrado["genero"].isin(generos)]

    if disponibilidade == "Disponiveis":
        filtrado = filtrado[filtrado["disponivel"] == "sim"]
    elif disponibilidade == "Emprestados":
        filtrado = filtrado[filtrado["disponivel"] == "nao"]

    filtrado = filtrado[
        (filtrado["ano"] >= ano_min) & (filtrado["ano"] <= ano_max)
    ]

    return filtrado


def exportar_csv(df):
    return df.to_csv(index=False).encode("utf-8")


def exibir_metricas(df):
    total = len(df)
    disponiveis = (df["disponivel"] == "sim").sum()
    emprestados = total - disponiveis
    autores_unicos = df["autor"].nunique()
    generos_unicos = df["genero"].nunique()
    ano_medio = round(df["ano"].mean(), 1) if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de livros", total)
    col2.metric("Disponiveis", disponiveis)
    col3.metric("Emprestados", emprestados)
    col4.metric("Autores unicos", autores_unicos)

    col5, col6 = st.columns(2)
    col5.metric("Generos cadastrados", generos_unicos)
    col6.metric("Ano medio de publicacao", ano_medio)


def grafico_livros_por_genero(df):
    contagem = df["genero"].value_counts().head(10)

    figura, eixo = plt.subplots(figsize=(8, 4))
    contagem.plot(kind="bar", color="#4C78A8", ax=eixo)
    eixo.set_title("Livros por genero (top 10)")
    eixo.set_xlabel("Genero")
    eixo.set_ylabel("Quantidade")
    eixo.tick_params(axis="x", rotation=45)
    figura.tight_layout()
    return figura


def grafico_disponibilidade(df):
    contagem = df["disponivel"].value_counts()
    rotulos = {
        "sim": "Disponivel",
        "nao": "Emprestado",
    }
    nomes = [rotulos.get(indice, indice) for indice in contagem.index]
    cores = ["#59A14F", "#E15759"]

    figura, eixo = plt.subplots(figsize=(5, 5))
    eixo.pie(
        contagem.values,
        labels=nomes,
        autopct="%1.1f%%",
        colors=cores[: len(contagem)],
        startangle=90,
    )
    eixo.set_title("Distribuicao de disponibilidade")
    figura.tight_layout()
    return figura


def grafico_livros_por_decada(df):
    df_decada = df.copy()
    df_decada["decada"] = (df_decada["ano"] // 10) * 10
    contagem = df_decada["decada"].value_counts().sort_index()

    figura, eixo = plt.subplots(figsize=(8, 4))
    contagem.plot(kind="bar", color="#F28E2B", ax=eixo)
    eixo.set_title("Livros por decada de publicacao")
    eixo.set_xlabel("Decada")
    eixo.set_ylabel("Quantidade")
    eixo.tick_params(axis="x", rotation=45)
    figura.tight_layout()
    return figura


def secao_importacao():
    st.sidebar.header("Importacao de dados")

    opcao = st.sidebar.radio(
        "Fonte do arquivo CSV",
        ["Arquivo de exemplo", "Upload de arquivo"],
    )

    if opcao == "Arquivo de exemplo":
        nome_arquivo = st.sidebar.selectbox(
            "Escolha um arquivo de exemplo",
            list(ARQUIVOS_EXEMPLO.keys()),
        )
        caminho = ARQUIVOS_EXEMPLO[nome_arquivo]

        if st.sidebar.button("Carregar exemplo", use_container_width=True):
            try:
                resultado = carregar_csv(caminho, nome_arquivo)
                st.sidebar.success(
                    f"{resultado['carregados']} livro(s) carregado(s)."
                )
                if resultado["ignorados"]:
                    st.sidebar.warning(
                        f"{resultado['ignorados']} linha(s) ignorada(s)."
                    )
            except ArquivoCsvError as erro:
                st.sidebar.error(str(erro))
    else:
        arquivo_enviado = st.sidebar.file_uploader(
            "Envie um arquivo .csv",
            type=["csv"],
        )

        if arquivo_enviado is not None and st.sidebar.button(
            "Carregar upload", use_container_width=True
        ):
            try:
                conteudo = arquivo_enviado.getvalue()
                if not conteudo:
                    raise ArquivoCsvError("O arquivo enviado esta vazio.")

                caminho_temporario = os.path.join(
                    DIRETORIO_DATA, "_upload_temporario.csv"
                )
                with open(caminho_temporario, "wb") as arquivo:
                    arquivo.write(conteudo)

                resultado = carregar_csv(caminho_temporario, arquivo_enviado.name)
                os.remove(caminho_temporario)

                st.sidebar.success(
                    f"{resultado['carregados']} livro(s) carregado(s)."
                )
                if resultado["ignorados"]:
                    st.sidebar.warning(
                        f"{resultado['ignorados']} linha(s) ignorada(s)."
                    )
            except ArquivoCsvError as erro:
                st.sidebar.error(str(erro))


def secao_cadastro_manual():
    st.subheader("Cadastro manual de livro")
    st.caption(
        "Funcionalidade livre: cadastre novos titulos diretamente na aplicacao."
    )

    with st.form("formulario_cadastro_livro"):
        codigo = st.text_input("Codigo")
        titulo = st.text_input("Titulo")
        autor = st.text_input("Autor")
        ano = st.number_input("Ano", min_value=0, max_value=date.today().year, value=2000)
        genero = st.text_input("Genero")
        disponivel = st.selectbox("Disponivel", ["sim", "nao"])
        enviado = st.form_submit_button("Cadastrar livro")

    if enviado:
        if not codigo or not titulo or not autor:
            st.error("Preencha codigo, titulo e autor.")
            return

        livro = Livro(
            codigo=codigo.strip(),
            titulo=titulo.strip(),
            autor=autor.strip(),
            ano=int(ano),
            genero=genero.strip() or "Nao informado",
            disponivel=disponivel == "sim",
        )

        try:
            st.session_state.biblioteca.adicionar_livro(livro, silencioso=True)
            st.success(f"Livro '{livro.titulo}' cadastrado com sucesso.")
            st.rerun()
        except CadastroDuplicadoError as erro:
            st.error(str(erro))


def secao_ranking_autores(df):
    st.subheader("Ranking de autores")
    st.caption("Funcionalidade livre: autores com mais livros no acervo filtrado.")

    ranking = (
        df.groupby("autor")
        .size()
        .reset_index(name="quantidade")
        .sort_values(["quantidade", "autor"], ascending=[False, True])
        .head(10)
    )

    if ranking.empty:
        st.info("Nao ha dados para exibir o ranking.")
        return

    st.dataframe(ranking, use_container_width=True, hide_index=True)


def main():
    st.set_page_config(
        page_title="Biblioteca CEFET",
        page_icon="📚",
        layout="wide",
    )

    inicializar_sessao()

    st.title("Sistema de Biblioteca")
    st.write(
        "Aplicacao Streamlit para importar, visualizar, filtrar e exportar "
        "dados do acervo, reaproveitando as classes do sistema desenvolvido "
        "nos trabalhos anteriores."
    )

    secao_importacao()

    biblioteca = st.session_state.biblioteca
    df = livros_para_dataframe(biblioteca)

    if df.empty:
        st.info(
            "Nenhum livro carregado. Use a barra lateral para importar um "
            "arquivo CSV de exemplo ou enviar o seu proprio arquivo."
        )
        secao_cadastro_manual()
        return

    if st.session_state.arquivo_carregado:
        st.success(f"Arquivo carregado: {st.session_state.arquivo_carregado}")

    exibir_metricas(df)

    st.subheader("Filtros")
    col_filtro1, col_filtro2, col_filtro3 = st.columns(3)

    with col_filtro1:
        filtro_titulo = st.text_input("Buscar por titulo")
        filtro_autor = st.text_input("Buscar por autor")

    with col_filtro2:
        generos_disponiveis = sorted(df["genero"].dropna().unique())
        filtro_generos = st.multiselect("Generos", generos_disponiveis)
        filtro_disponibilidade = st.selectbox(
            "Disponibilidade",
            ["Todos", "Disponiveis", "Emprestados"],
        )

    with col_filtro3:
        ano_minimo = int(df["ano"].min())
        ano_maximo = int(df["ano"].max())
        filtro_ano = st.slider(
            "Intervalo de anos",
            min_value=ano_minimo,
            max_value=ano_maximo,
            value=(ano_minimo, ano_maximo),
        )

    df_filtrado = aplicar_filtros(
        df,
        filtro_titulo,
        filtro_autor,
        filtro_generos,
        filtro_disponibilidade,
        filtro_ano[0],
        filtro_ano[1],
    )

    st.subheader("Acervo de livros")
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)
    st.caption(f"Exibindo {len(df_filtrado)} de {len(df)} livro(s).")

    st.subheader("Exportacao")
    nome_exportacao = (
        st.session_state.arquivo_carregado or "acervo_biblioteca"
    ).replace(".csv", "_filtrado.csv")
    st.download_button(
        label="Baixar dados filtrados em CSV",
        data=exportar_csv(df_filtrado),
        file_name=nome_exportacao,
        mime="text/csv",
        use_container_width=False,
    )

    st.subheader("Visualizacoes")
    if df_filtrado.empty:
        st.warning("Ajuste os filtros para gerar os graficos.")
    else:
        col_grafico1, col_grafico2 = st.columns(2)

        with col_grafico1:
            st.pyplot(grafico_livros_por_genero(df_filtrado))

        with col_grafico2:
            st.pyplot(grafico_disponibilidade(df_filtrado))

        st.pyplot(grafico_livros_por_decada(df_filtrado))

    aba_cadastro, aba_ranking = st.tabs(
        ["Cadastro manual", "Ranking de autores"]
    )

    with aba_cadastro:
        secao_cadastro_manual()

    with aba_ranking:
        secao_ranking_autores(df_filtrado)


if __name__ == "__main__":
    main()
