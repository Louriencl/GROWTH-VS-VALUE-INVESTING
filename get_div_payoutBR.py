import json
import re
import pyperclip  # pip install pyperclip

def read_block():
    print("⏳ Cole o JSON (termine com uma linha vazia). Ctrl+C para sair.")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "":
            break
        lines.append(line)
    return "\n".join(lines).strip()

def try_json_parse_candidates(raw):
    # Caso 1: o usuário colou só o array [...]
    if raw.startswith("["):
        try:
            return json.loads(raw)
        except Exception:
            pass
    # Caso 2: bloco contendo "payOutCompanyIndicators": [...]
    m = re.search(r'"payOutCompanyIndicators"\s*:\s*(\[[\s\S]*?\])', raw)
    if m:
        try:
            return json.loads(m.group(1))
        except Exception:
            pass
    # Caso 3: pegar o primeiro array que tenha year e value
    for m in re.finditer(r'\[[\s\S]*?\]', raw):
        candidate = m.group(0)
        if re.search(r'"year"\s*:\s*', candidate) and re.search(r'"value"\s*:\s*', candidate):
            try:
                return json.loads(candidate)
            except Exception:
                continue
    return None

def normalize_pairs(obj_list):
    out = []
    for it in obj_list:
        if isinstance(it, dict) and "year" in it and "value" in it:
            y = str(it["year"])
            try:
                v = float(it["value"])
            except Exception:
                try:
                    v = float(str(it["value"]).replace(",", "."))
                except Exception:
                    continue
            out.append((y, v))
    return out

def main():
    while True:
        try:
            raw = read_block()
            if not raw:
                continue

            arr = try_json_parse_candidates(raw)
            if arr is None:
                print("❌ Não encontrei um array com year/value.\n")
                continue

            pairs = normalize_pairs(arr)

            # Filtrar apenas 2016–2024 e ordenar
            filtered = []
            for y, v in pairs:
                try:
                    yi = int(y)
                    if 2016 <= yi <= 2024:
                        filtered.append((yi, v))
                except:
                    pass
            filtered.sort(key=lambda t: t[0])

            if not filtered:
                print("❌ Nenhum dado entre 2016 e 2024.\n")
                continue

            # Imprime ANO e VALOR (pra conferir)
            print("\n📋 Ano\tValor")
            for y, v in filtered:
                print(f"{y}\t{v:.2f}")

            # Copia pro clipboard **apenas os valores**, um por linha
            only_values = "\n".join(f"{v:.2f}" for _, v in filtered)
            pyperclip.copy(only_values)

            print("\n✅ Copiei para o clipboard apenas os valores (um por linha). Cole no Excel.\n" + "-"*50)

        except KeyboardInterrupt:
            print("\n👋 Encerrado.")
            break

if __name__ == "__main__":
    main()
