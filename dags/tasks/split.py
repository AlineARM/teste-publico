import os
import pandas as pd
import shutil

EXTRACT_DIR = "/tmp/arquivo_teste"
UPLOAD_DIR = "/tmp/upload"
CHUNK_SIZE = 10000  # ajustado para teste rápido
LOCAL_ZIP_PATH = "/tmp/arquivo_teste.zip"
TARGET_FILE_PATTERN = "votacao_candidato_munzona_2022_BRASIL.csv"

def split():
    """Divide os arquivos CSV em partes menores e move arquivos alvo para pasta upload"""
    if not os.path.exists(EXTRACT_DIR):
        print(f"Pasta {EXTRACT_DIR} não encontrada. Execute o unzip primeiro.")
        return

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    for file_name in os.listdir(EXTRACT_DIR):
        print(f"Extracting {file_name}")
        file_path = os.path.join(EXTRACT_DIR, file_name)
        if file_name.endswith(".csv") and file_name == TARGET_FILE_PATTERN:
            print(f"Lendo CSV {file_path} em chunks de {CHUNK_SIZE} linhas")

            chunk_files = []
            for i, chunk_df in enumerate(pd.read_csv(file_path, sep=";", encoding="latin1", chunksize=CHUNK_SIZE)):
                chunk_file = os.path.join(EXTRACT_DIR, f"{file_name}_part{i}.csv")
                chunk_df.to_csv(chunk_file, index=False, sep=";", encoding="latin1")
                print(f"Arquivo {chunk_file} criado com {len(chunk_df)} linhas")
                chunk_files.append(chunk_file)

            # remover CSV original
            os.remove(file_path)
            print(f"Arquivo original {file_path} removido")

            # mover chunks do arquivo alvo para /tmp/upload
            for chunk_file in chunk_files:
                dest_file = os.path.join(UPLOAD_DIR, os.path.basename(chunk_file))
                shutil.move(chunk_file, dest_file)
                print(f"Arquivo {chunk_file} movido para {UPLOAD_DIR}")

    # remover zip
    if os.path.exists(LOCAL_ZIP_PATH):
        os.remove(LOCAL_ZIP_PATH)
        print(f"Arquivo zip {LOCAL_ZIP_PATH} removido")

if __name__ == "__main__":
    split()
