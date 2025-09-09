# Infraestrutura de Dados com Docker Compose

Este projeto utiliza Docker Compose para orquestrar uma infraestrutura de dados local contendo **Apache Airflow**, **PostgreSQL** e **MinIO**.

## Sumário
- [Serviços](#serviços)
  - [PostgreSQL](#1-postgres)
  - [MinIO](#2-minio)
  - [MinIO Init](#3-minio-init)
  - [Airflow Webserver](#4-airflow-webserver)
  - [Airflow Scheduler](#5-airflow-scheduler)
- [Como usar](#como-usar)
- [Estrutura de Pastas](#estrutura-de-pastas)

---

## Serviços

### 1. Postgres
**O que é?**
> Contêiner que executa o sistema de gerenciamento de banco de dados relacional PostgreSQL.

**Imagem Docker:**
```
postgres:14
```

**Configurações Principais:**
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`: Configuram usuário, senha e nome do banco inicial (`eleicoes`).
- `ports`: `5432:5432` (acesso externo ao banco).

**Função no Projeto:**
> Banco de dados de metadados para o Apache Airflow.

---

### 2. MinIO
**O que é?**
> Servidor de armazenamento de objetos compatível com a API do Amazon S3.

**Imagem Docker:**
```
minio/minio
```

**Configurações Principais:**
- `command`: Inicia o servidor apontando para `/data` e define o console web na porta `9001`.
- `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`: Credenciais de administrador.
- `ports`: `9000` (API), `9001` (console web).

**Função no Projeto:**
> Funciona como "Data Lake" local para arquivos brutos/processados manipulados pelos pipelines do Airflow.

---

### 3. MinIO Init
**O que é?**
> Contêiner temporário para inicialização do bucket.

**Imagem Docker:**
```
minio/mc
```

**Configurações Principais:**
- `depends_on`: Garante que inicia após o MinIO.
- `entrypoint`: Script que espera 5s, configura alias e cria o bucket `eleicoes-bucket`.

**Função no Projeto:**
> Automatiza a criação do bucket necessário para o projeto.

---

### 4. Airflow Webserver
**O que é?**
> Interface de usuário web do Apache Airflow.

**Imagem Docker:**
```
apache/airflow:2.9.1-python3.9
```

**Configurações Principais:**
- `AIRFLOW__CORE__EXECUTOR`: LocalExecutor.
- `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`: String de conexão com o Postgres.
- `volumes`: Mapeia `./dags` e `requirements.txt`.
- `command`: Instala dependências, inicializa DB, cria usuário admin e inicia webserver.
- `ports`: `8080:8080` (interface web).

**Função no Projeto:**
> Interface gráfica para monitorar e gerenciar pipelines (DAGs).

---

### 5. Airflow Scheduler
**O que é?**
> Serviço responsável por monitorar DAGs e executar tarefas agendadas.

**Imagem Docker:**
```
apache/airflow:2.9.1-python3.9
```

**Configurações Principais:**
- Mesmas configurações de ambiente e volumes do webserver.
- `command`: Instala dependências, inicializa DB, cria usuário admin e inicia o scheduler.

**Função no Projeto:**
> Executa pipelines de dados automaticamente conforme agendamento.

---

## Como usar

1. Instale o [Docker](https://docs.docker.com/get-docker/) e [Docker Compose](https://docs.docker.com/compose/install/).
2. Clone este repositório e navegue até a pasta do projeto.
3. Execute:
   ```sh
   docker-compose up
   ```
4. Acesse as interfaces:
   - Airflow: [http://localhost:8080](http://localhost:8080)
   - MinIO: [http://localhost:9001](http://localhost:9001)

---

## Estrutura de Pastas

```
├── dags/                # DAGs do Airflow
├── data/
│   ├── minio/           # Dados do MinIO
│   └── postgres/        # Dados do Postgres
├── docker-compose.yml   # Orquestração dos serviços
├── requirements.txt     # Dependências Python dos DAGs
└── readme.md            # Documentação do projeto
```

---

## Referências
- [Apache Airflow](https://airflow.apache.org/)
- [PostgreSQL](https://www.postgresql.org/)
- [MinIO](https://min.io/)
- [Docker Compose](https://docs.docker.com/compose/)
# desafio-arquitetura
