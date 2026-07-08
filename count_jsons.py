import zipfile
import io

def count_jsons_in_nested_zips(zip_path):
    total = 0
    with zipfile.ZipFile(zip_path, 'r') as zf:
        for name in zf.namelist():
            if name.lower().endswith('.zip'):
                with zf.open(name) as f:
                    with zipfile.ZipFile(io.BytesIO(f.read())) as inner:
                        json_files = [n for n in inner.namelist() if n.endswith('.json')]
                        total += len(json_files)
                        if json_files:
                            print(f"  {name}: {len(json_files)} JSONs")
    return total

if __name__ == "__main__":
    path = "raw/openai_exports/TecnoResgate99-OpenAI-export.zip"
    total = count_jsons_in_nested_zips(path)
    print(f"Total de JSONs: {total}")