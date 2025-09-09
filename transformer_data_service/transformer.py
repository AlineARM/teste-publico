import os
import time
from io import BytesIO

import pandas as pd
from datetime import datetime
from minio import Minio
import psycopg2
from psycopg2 import sql, extras

# =====================================================
# Configurações
# =====================================================
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "admin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "admin123")
BUCKET_NAME = os.getenv("BUCKET_NAME", "eleicoes-bucket")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "eleicoes")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
POSTGRES_RETRY = int(os.getenv("POSTGRES_RETRY", 10))
POSTGRES_RETRY_INTERVAL = int(os.getenv("POSTGRES_RETRY_INTERVAL", 5))  # segundos

# =====================================================
# Conexões
# =====================================================
def connect_minio():
    print("Conectando ao MinIO...")
    return Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False
    )

def connect_postgres(retries=POSTGRES_RETRY, interval=POSTGRES_RETRY_INTERVAL):
    attempt = 0
    while attempt < retries:
        try:
            print(f"Tentando conectar ao PostgreSQL (tentativa {attempt + 1})...")
            conn = psycopg2.connect(
                host=POSTGRES_HOST,
                dbname=POSTGRES_DB,
                user=POSTGRES_USER,
                password=POSTGRES_PASSWORD
            )
            conn.autocommit = True
            print("Conexão com PostgreSQL estabelecida.")
            return conn
        except psycopg2.OperationalError as e:
            print(f"Falha ao conectar: {e}")
            attempt += 1
            time.sleep(interval)
    raise Exception("Não foi possível conectar ao PostgreSQL após várias tentativas.")

# =====================================================
# Criação das tabelas
# =====================================================
def create_tables(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS votos (
                cod_municipio TEXT,
                nome_municipio TEXT,
                cod_candidato TEXT,
                nome_candidato TEXT,
                qt_votos INT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS jobs_queue (
                id SERIAL PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'new',
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)
        conn.commit()
    print("Tabelas 'votos' e 'jobs_queue' verificadas/criadas.")

# =====================================================
# Processamento da fila de jobs (todos os arquivos do bucket)
# =====================================================
def process_job_queue(client, conn):
    with conn.cursor() as cur:
        # busca o primeiro job novo
        cur.execute("""
            SELECT id
            FROM jobs_queue
            WHERE status = 'new'
            ORDER BY created_at ASC
            LIMIT 1
        """)
        job = cur.fetchone()
        if not job:
            print("Nenhum job novo encontrado.")
            return

        job_id = job[0]
        print(f"Job encontrado: {job_id}")

        # marca como in progress
        cur.execute("""
            UPDATE jobs_queue
            SET status = 'in progress', updated_at = NOW()
            WHERE id = %s
        """, (job_id,))
        conn.commit()

    try:
        # lista todos os objetos no bucket
        objects = client.list_objects(BUCKET_NAME, recursive=True)
        for obj in objects:
            object_name = obj.object_name
            print(f"Baixando {object_name} do MinIO...")

            # lê CSV direto do MinIO
            response = client.get_object(BUCKET_NAME, object_name)
            file_bytes = BytesIO(response.read())

            # tenta ler com latin1 e fallback para utf-8 com erros ignorados
            try:
                df = pd.read_csv(file_bytes, sep=";", encoding="latin1")
            except UnicodeDecodeError:
                print(f"Falha ao ler {object_name} como latin1, tentando utf-8 com substituição...")
                file_bytes.seek(0)  # reinicia ponteiro
                df = pd.read_csv(file_bytes, sep=";", encoding="utf-8", errors="replace")

            print(f"{object_name} lido com {len(df)} linhas.")

            # seleciona e renomeia colunas
            if "QT_VOTOS" in df.columns:
                df = df[["CD_MUNICIPIO", "NM_MUNICIPIO", "SQ_CANDIDATO", "NM_CANDIDATO", "QT_VOTOS"]]
                df = df.rename(columns={
                    "CD_MUNICIPIO": "cod_municipio",
                    "NM_MUNICIPIO": "nome_municipio",
                    "SQ_CANDIDATO": "cod_candidato",
                    "NM_CANDIDATO": "nome_candidato",
                    "QT_VOTOS": "qt_votos"
                })
            elif "QT_VOTOS_NOMINAIS_VALIDOS" in df.columns:
                df = df[["CD_MUNICIPIO", "NM_MUNICIPIO", "SQ_CANDIDATO", "NM_CANDIDATO", "QT_VOTOS_NOMINAIS_VALIDOS"]]
                df = df.rename(columns={
                    "CD_MUNICIPIO": "cod_municipio",
                    "NM_MUNICIPIO": "nome_municipio",
                    "SQ_CANDIDATO": "cod_candidato",
                    "NM_CANDIDATO": "nome_candidato",
                    "QT_VOTOS_NOMINAIS_VALIDOS": "qt_votos"
                })
            else:
                raise Exception("Nenhuma coluna de votos encontrada no arquivo.")

            # insere no PostgreSQL
            with conn.cursor() as cur:
                values = [tuple(x) for x in df.to_numpy()]
                insert_query = sql.SQL("""
                    INSERT INTO votos (cod_municipio, nome_municipio, cod_candidato, nome_candidato, qt_votos)
                    VALUES %s
                """)
                extras.execute_values(cur, insert_query, values, page_size=1000)
                conn.commit()

            # remove do MinIO após processar
            client.remove_object(BUCKET_NAME, object_name)
            print(f"{object_name} removido do MinIO.")

        # remove o job da fila
        with conn.cursor() as cur:
            cur.execute("DELETE FROM jobs_queue WHERE id = %s", (job_id,))
            conn.commit()
        print(f"Job {job_id} finalizado e removido da fila.")

    except Exception as e:
        print(f"Erro processando job {job_id}: {e}")
        # opcional: volta o status para 'new' para tentar novamente
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE jobs_queue
                SET status = 'new', updated_at = NOW()
                WHERE id = %s
            """, (job_id,))
            conn.commit()

# =====================================================
# Loop principal
# =====================================================
if __name__ == "__main__":
    client = connect_minio()
    conn = connect_postgres()
    create_tables(conn)

    print("Iniciando loop de processamento de jobs...")
    while True:
        try:
            process_job_queue(client, conn)
        except Exception as e:
            print(f"Erro processando a fila de jobs: {e}")
        print("Aguardando 1 minutos para próxima verificação...")
        time.sleep(60 * 1)
