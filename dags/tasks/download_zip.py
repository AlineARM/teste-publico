import requests

LOCAL_ZIP_PATH = "/tmp/arquivo_teste.zip"
ZIP_URL = "http://apache:80/arquivo_teste.zip"

def download_zip():
    print(f"Baixando arquivo de {ZIP_URL}")
    response = requests.get(ZIP_URL, stream=True)
    response.raise_for_status()
    with open(LOCAL_ZIP_PATH, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"Arquivo baixado em {LOCAL_ZIP_PATH}")

if __name__ == "__main__":
    download_zip()