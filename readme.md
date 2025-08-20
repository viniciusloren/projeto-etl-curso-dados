# Projeto ETL - IBGE SIDRA

Este projeto implementa um **pipeline de ETL (Extract, Transform, Load)** que coleta dados do IBGE - SIDRA, realiza tratamanetos e armazena em um banco SQLite.
Foi desenvolvido como estudo prático para entender processos de ETL e sua automação.

---

## Estrutura do Projeto

etl/
│── pipeline.py # Script principal do ETL (agendamento e execução)
│── extract.py # Extração dos dados do IBGE-SIDRA
│── conversion.py # Transformação e limpeza dos dados
│── load.py # Carregamento dos dados no banco SQLite
│── utils.py # Funções auxiliares (ex: logs)
│── README.md # Documentação do projeto
│
└── data/
├── staging/ # Área temporária para CSVs extraídos
└── database.db # Banco SQLite final

---

## Tecnologias/Bibliotecas Utilizadas

- **Python 3.12**
- **Bibliotecas**:
  - `pandas`
  - `requests`
  - `sqlite3`
  - `schedule`
- **Banco de Dados**: SQLite
- **Fonte de Dados**: API do IBGE-SIDRA

---

## Como Executar o Projeto

1. Clone este repositório:
   ```bash
   git clone https://github.com/viniciusloren/projeto-etl-curso-dados.git
   cd PROJETO-DADOS/etl

2. Execute o pipeline (ETL):

   python pipeline.py