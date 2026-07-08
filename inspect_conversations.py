import zipfile
import io
import json

def inspect_conversations_file():
    zip_path = "raw/openai_exports/TecnoResgate99-OpenAI-export.zip"
    with zipfile.ZipFile(zip_path, 'r') as zf:
        zips = [n for n in zf.namelist() if n.endswith('.zip') and 'Conversations' in n]
        if not zips:
            print("Nenhum ZIP de conversas encontrado.")
            return
        first_zip = zips[0]
        with zf.open(first_zip) as f:
            with zipfile.ZipFile(io.BytesIO(f.read())) as inner:
                # Abre o primeiro arquivo conversations-*.json
                for inner_name in inner.namelist():
                    if inner_name.startswith('conversations-') and inner_name.endswith('.json'):
                        with inner.open(inner_name) as jf:
                            data = json.load(jf)
                            print(f"Arquivo: {inner_name}")
                            print(f"Tipo: {type(data)}")
                            if isinstance(data, list):
                                print(f"Total de itens na lista: {len(data)}")
                                if data:
                                    first = data[0]
                                    print(f"Tipo do primeiro item: {type(first)}")
                                    if isinstance(first, dict):
                                        print(f"Chaves do primeiro item: {list(first.keys())}")
                                        # Verifica se há uma chave 'messages'
                                        if 'messages' in first:
                                            print(f"Número de mensagens: {len(first['messages'])}")
                                            # Mostra a primeira mensagem
                                            if first['messages']:
                                                print("Primeira mensagem:", json.dumps(first['messages'][0], indent=2)[:300])
                                        else:
                                            print("O primeiro item não tem chave 'messages'.")
                                            # Procura por outras chaves que possam conter mensagens
                                            for key in first.keys():
                                                if isinstance(first[key], list) and len(first[key]) > 0:
                                                    print(f"Chave '{key}' é uma lista com {len(first[key])} itens. Exemplo:")
                                                    print(json.dumps(first[key][0], indent=2)[:300])
                            else:
                                print("Não é uma lista.")
                        break  # só inspeciona o primeiro arquivo
                    else:
                        continue

if __name__ == "__main__":
    inspect_conversations_file()