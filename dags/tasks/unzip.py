import os
import zipfile

LOCAL_ZIP_PATH = "/tmp/arquivo_teste.zip"
EXTRACT_DIR = "/tmp/arquivo_teste"

def unzip():
    """Descompacta o arquivo ZIP em EXTRACT_DIR"""
    if not os.path.exists(LOCAL_ZIP_PATH):
        print(f"Arquivo {LOCAL_ZIP_PATH} não encontrado.")
        return

    print(f"Extraindo {LOCAL_ZIP_PATH} para {EXTRACT_DIR}")
    with zipfile.ZipFile(LOCAL_ZIP_PATH, "r") as zip_ref:
        zip_ref.extractall(EXTRACT_DIR)
    print(f"Arquivos extraídos para {EXTRACT_DIR}")

if __name__ == "__main__":
    unzip()
