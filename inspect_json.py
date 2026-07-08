import zipfile
import io
import json

def inspect_first_json():
    zip_path = "raw/openai_exports/TecnoResgate99-OpenAI-export.zip"
    with zipfile.ZipFile(zip_path, 'r') as zf:
        # Encontra o primeiro ZIP que parece ser de conversas
        zips = [n for n in zf.namelist() if n.endswith('.zip') and 'Conversations' in n]
        if not zips:
            print("Nenhum ZIP de conversas encontrado.")
            return
        first_zip = zips[0]
        print(f"Analisando: {first_zip}")

        with zf.open(first_zip) as f:
            with zipfile.ZipFile(io.BytesIO(f.read())) as inner:
                jsons = [n for n in inner.namelist() if n.endswith('.json')]
                if not jsons:
                    print("Nenhum JSON dentro do ZIP.")
                    return
                first_json = jsons[0]
                with inner.open(first_json) as jf:
                    data = json.load(jf)
                    print(f"Tipo do dado: {type(data)}")
                    if isinstance(data, dict):
                        print(f"Chaves principais: {list(data.keys())}")
                        # Mostra um exemplo do conteúdo
                        print("Exemplo de conteúdo (primeiros 500 caracteres):")
                        print(json.dumps(data, indent=2)[:500])
                    elif isinstance(data, list):
                        print(f"É uma lista com {len(data)} itens.")
                        if data:
                            print("Primeiro item da lista:")
                            print(json.dumps(data[0], indent=2)[:500])
                    else:
                        print("Tipo desconhecido.")
                        print(data)

if __name__ == "__main__":
    inspect_first_json()