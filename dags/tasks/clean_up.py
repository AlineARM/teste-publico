import os
import shutil

EXTRACT_DIR = "/tmp/arquivo_teste"
LOCAL_ZIP_PATH = "/tmp/arquivo_teste.zip"

def clean_up():
    print("Iniciando limpeza de arquivos temporários...")
    # Apaga pasta de extração
    if os.path.exists(EXTRACT_DIR):
        shutil.rmtree(EXTRACT_DIR)
        print(f"Pasta {EXTRACT_DIR} removida")
    os.makedirs(EXTRACT_DIR, exist_ok=True)

    # Remove zip antigo
    if os.path.exists(LOCAL_ZIP_PATH):
        os.remove(LOCAL_ZIP_PATH)
        print(f"Arquivo zip {LOCAL_ZIP_PATH} removido")

if __name__ == "__main__":
    clean_up()