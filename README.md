# Datathon FIAP - Passos Mágicos

Este projeto utiliza recursos da análise e ciência de dados para identificar alunos em risco de defasagem na Associação Passos Mágicos, baseando-se em dados de 2022 a 2024.

## Arquitetura do projeto

O projeto segue o padrão de **Arquitetura Medalhão**:

- **Data Pipeline:** Ingestão de dados (Bronze -> Silver -> Gold) com persistência em SQLite.
- **Machine Learning:** Modelo Random Forest otimizado para **Recall (81%)**, visando reduzir falsos negativos.
- **API:** Backend em FastAPI com validação de dados com Pydantic e documentação com Swagger.
- **Frontend:** Interface interativa em Streamlit para que o usuário consiga interagir com o modelo preditivo.

## Tecnologias utilizadas

- **Linguagem:** Python 3.12+ (Gerenciado com `uv`)
- **ML:** Scikit-Learn, Imbalanced-Learn (SMOTE)
- **API:** FastAPI, Uvicorn
- **Dashboard:** Streamlit

## Demonstração de funcionalidades

Confira a [documentação da API](https://datathon-defasagem.onrender.com/docs):

![API do FastAPI com documentação Swagger.](/assets/api_usage.gif)

Confira o [sistema de predição de risco de defasagem](https://datathon-defasagem-fiap.streamlit.app/) em ação categorizando um aluno em tempo real:

![Interface do Streamlit com predição de risco de defasagem.](assets/app_usage.gif)

## Como executar

Para rodar o projeto, certifique-se que você tenha instalado os seguintes pré-requisitos:

- Git
- Python 3.12+ e uv

<details>
    <summary><b>Passo-a-passo:</b></summary>

1. Clone o repositório:
   ```
   git clone https://github.com/umpuela/datathon-defasagem.git
   cd datathon-defasagem
   ```
2. Faça uma cópia do arquivo `.env-example`, o renomeie como `.env` na raiz e configure o ambiente:
   ```bash
   cp .env-example .env
   ```
3. Instale as dependências:
   ```bash
   uv sync
   ```
4. **Ative o ambiente virtual:**
   ```shell
   source .venv/bin/activate  # Linux/Mac
   # .venv\Scripts\activate   # Windows
   ```
5. **Treine o modelo:**
   ```shell
   uv run -m datathon_defasagem.train.train
   ```
6. **Inicie a API (terminal 1):**

   ```shell
   uv run uvicorn datathon_defasagem.api.main:app --reload
   ```

7. **Inicie o frontend (terminal 2):**

   ```shell
   uv run streamlit run src/datathon_defasagem/app/dashboard.py
   ```

Acesse a API e o frontend localmente:

- API: `http://localhost:8000`
- Frontend: `http://localhost:8501`

</details>
