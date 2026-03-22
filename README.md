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
- **DevOps:** Docker & Docker Compose

## Como executar

1. Certifique-se de ter o Docker instalado.
2. Clone o repositório.
3. Execute o comando:
   ```bash
   docker-compose up --build
   ```
4. Acesse o Dashboard em `http://localhost:8501`.
