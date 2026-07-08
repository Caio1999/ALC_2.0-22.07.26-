import zipfile
import io
import json
from collections import defaultdict

def inspect_all_jsons():
    zip_path = "raw/openai_exports/TecnoResgate99-OpenAI-export.zip"
    total_json = 0
    found_conversations = []

    with zipfile.ZipFile(zip_path, 'r') as zf:
        for name in zf.namelist():
            if not name.lower().endswith('.zip'):
                continue
            print(f"\nAnalisando: {name}")
            with zf.open(name) as f:
                with zipfile.ZipFile(io.BytesIO(f.read())) as inner:
                    json_files = [n for n in inner.namelist() if n.endswith('.json')]
                    if not json_files:
                        continue
                    print(f"  JSONs encontrados: {len(json_files)}")
                    for jf in json_files:
                        total_json += 1
                        with inner.open(jf) as j:
                            try:
                                data = json.load(j)
                                data_type = type(data).__name__
                                print(f"    {jf}: tipo={data_type}", end="")
                                if isinstance(data, dict):
                                    keys = list(data.keys())
                                    print(f", chaves={keys[:5]}", end="")
                                    # Verifica se parece uma conversa
                                    if 'messages' in keys or 'conversation' in keys:
                                        found_conversations.append((name, jf))
                                        print(" *** POSSÍVEL CONVERSA ***", end="")
                                elif isinstance(data, list) and data:
                                    print(f", primeiro item tipo={type(data[0]).__name__}", end="")
                                    if isinstance(data[0], dict) and 'messages' in data[0]:
                                        found_conversations.append((name, jf))
                                        print(" *** POSSÍVEL CONVERSA ***", end="")
                                print()
                            except Exception as e:
                                print(f"    {jf}: erro ao ler ({e})")

    print(f"\nTotal de JSONs processados: {total_json}")
    if found_conversations:
        print(f"Arquivos com possível estrutura de conversa: {len(found_conversations)}")
        for f in found_conversations:
            print(f"  - {f[0]} -> {f[1]}")
    else:
        print("Nenhum JSON com estrutura de conversa encontrado.")

if __name__ == "__main__":
    inspect_all_jsons()