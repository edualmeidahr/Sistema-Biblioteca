# Sistema de Biblioteca - TP Final

Este projeto finaliza o sistema de biblioteca desenvolvido ao longo da disciplina de Programacao em Python. A base orientada a objetos criada nos trabalhos anteriores foi mantida e expandida com leitura de arquivos CSV, tratamento de erros, testes automatizados e uma aplicacao web simples em Streamlit para visualizacao e exploracao do acervo.

O resultado e um sistema que consegue importar livros, validar dados, armazenar o acervo na classe `Biblioteca`, apresentar informacoes em tabela, calcular metricas, gerar graficos, aplicar filtros e exportar os dados filtrados.

## O que o projeto faz

O sistema foi construindo em etapas e, ao final, passou a reunir as principais funcionalidades pedidas nos TPs:

- modelagem do dominio com classes para `Livro`, `Usuario`, `Emprestimo` e `Biblioteca`;
- regras de negocio para cadastro, emprestimo e devolucao;
- excecoes proprias para representar erros do sistema;
- testes unitarios com `unittest`;
- leitura e manipulacao de dados de livros a partir de arquivos CSV usando `pandas`;
- interface interativa com `Streamlit` para consulta e visualizacao do acervo.

## Funcionalidades da aplicacao Streamlit

A aplicacao principal do TP4 esta em `src/app.py` e oferece:

- importacao de livros a partir de arquivos CSV de exemplo ou via upload;
- validacao das colunas obrigatorias do arquivo;
- exibicao dos livros carregados em tabela;
- metricas do acervo, como total de livros, disponibilidade, autores e generos;
- filtros por titulo, autor, genero, disponibilidade e intervalo de anos;
- graficos para analise visual do acervo;
- exportacao dos dados filtrados em CSV;
- cadastro manual de novos livros;
- ranking de autores com mais livros no acervo filtrado.

## Como os dados sao lidos e manipulados

A leitura dos arquivos CSV acontece na classe `Biblioteca`, no metodo `carregar_livros_de_csv()`. Nessa etapa:

1. o arquivo e validado para garantir que existe e nao esta vazio;
2. o `pandas` faz a leitura do CSV com `read_csv()`;
3. os nomes das colunas sao normalizados;
4. o sistema verifica se as colunas obrigatorias estao presentes;
5. linhas vazias ou invalidas sao ignoradas;
6. cada linha valida e convertida em um objeto `Livro`;
7. os livros sao adicionados ao acervo da `Biblioteca`, reaproveitando as regras de negocio do projeto.

Assim, mesmo usando `pandas` para a leitura e manipulacao inicial dos dados, o projeto continua fiel ao modelo orientado a objetos dos trabalhos anteriores.

## Reaproveitamento do sistema anterior

O TP4 nao foi feito do zero. A aplicacao web aproveita diretamente partes centrais do projeto ja existente:

- `Biblioteca`: concentra o acervo, a importacao dos dados e as regras principais do sistema;
- `Livro`: representa cada item carregado do CSV ou cadastrado manualmente;
- `Emprestimo` e `Usuario`: permanecem no projeto como parte da modelagem completa da biblioteca;
- `excecoes.py`: mantem as excecoes proprias usadas para sinalizar erros de cadastro, leitura e operacoes invalidas.

## Estrutura do projeto

```text
tp3/
├── README.md
├── requirements.txt
├── data/
│   ├── livros_exemplo.csv
│   └── livros_exemplo_grande.csv
├── docs/
│   ├── tp_classes_spec.pdf
│   ├── tp3_python.pdf
│   └── tp4_v2.pdf
└── src/
    ├── app.py
    ├── biblioteca.py
    ├── emprestimo.py
    ├── excecoes.py
    ├── livro.py
    ├── main.py
    ├── test_biblioteca.py
    └── usuario.py
```

## Descricao dos arquivos principais

- `src/app.py`: aplicacao Streamlit com filtros, metricas, graficos e exportacao.
- `src/biblioteca.py`: classe principal do sistema, incluindo leitura do CSV e regras do acervo.
- `src/livro.py`: definicao da classe `Livro`.
- `src/usuario.py`: definicao da classe `Usuario`.
- `src/emprestimo.py`: definicao da classe `Emprestimo`.
- `src/excecoes.py`: excecoes personalizadas do projeto.
- `src/main.py`: demonstracao em terminal das funcionalidades dos TPs anteriores.
- `src/test_biblioteca.py`: testes unitarios do sistema.
- `data/`: arquivos CSV usados para carga de dados.
- `docs/`: PDFs com os enunciados dos trabalhos.

## Instalacao

Instale as dependencias do projeto com:

```bash
pip install -r requirements.txt
```

## Execucao

### Aplicacao Streamlit (TP4)

Executa a interface web do sistema:

```bash
streamlit run src/app.py
```

### Demonstracao em terminal (TP2/TP3)

Executa uma demonstracao simples das operacoes de cadastro, busca, emprestimo e devolucao:

```bash
python src/main.py
```

### Testes unitarios (TP3)

Executa a suite de testes automatizados:

```bash
python -m unittest discover -s src -p "test_*.py" -v
```

## Funcionalidades livres implementadas

Foram implementadas duas funcionalidades adicionais coerentes com o dominio da biblioteca:

1. **Cadastro manual de livro**: formulario para incluir novos titulos diretamente pela interface.
2. **Ranking de autores**: tabela com os autores que possuem mais livros no acervo filtrado.

## Formato do CSV

O arquivo deve conter, no minimo, as seguintes colunas:

```text
codigo,titulo,autor,ano,genero,disponivel
```

O campo `disponivel` aceita valores como `sim` ou `nao`.

Os arquivos de exemplo fornecidos para testes estao na pasta `data/`.
