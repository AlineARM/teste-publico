import requests

LOCAL_ZIP_PATH = "/tmp/arquivo_teste.zip"
ZIP_URL = "https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_candidato_munzona/votacao_candidato_munzona_2022.zip"

def download_full():
    print(f"Baixando arquivo de {ZIP_URL}")
    response = requests.get(ZIP_URL, stream=True)
    response.raise_for_status()
    with open(LOCAL_ZIP_PATH, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"Arquivo baixado em {LOCAL_ZIP_PATH}")

if __name__ == "__main__":
    download_full()