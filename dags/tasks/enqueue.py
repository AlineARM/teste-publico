import os
import psycopg2

# -----------------------------
# Configurações
# -----------------------------
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "eleicoes")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")


# -----------------------------
# Conectar PostgreSQL
# -----------------------------
def connect_postgres():
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD
    )
    conn.autocommit = True
    return conn


# -----------------------------
# Inserir job na fila
# -----------------------------
def enqueue():
    conn = connect_postgres()
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO jobs_queue (object_name)
            VALUES ('upload_file')
            """
        )
    conn.close()
    print(f"Job para processar inserido na tabela jobs_queue.")


# -----------------------------
# Entry Point
# -----------------------------
if __name__ == "__main__":
    enqueue()
