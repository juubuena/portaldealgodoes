"""Junta os arquivos agregados num único JSON para o painel e confere se nada importante veio vazio.
Se a conferência falhar, o script para com erro: a ação do GitHub falha (o GitHub avisa por e-mail)
e o painel continua com os últimos dados bons, em vez de publicar números zerados."""
import json, glob, os, sys
out = sys.argv[1]
b = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(f"{out}/*.json")) if not os.path.basename(f).startswith(("_", "bundle"))}
b["_info"] = json.load(open(f"{out}/_info.json"))

# metas: o segredo PAINEL_METAS tem prioridade; sem ele, usa as metas guardadas no arquivo trancado (manual)
if not b.get("metas") and b.get("metas_padrao"):
    b["metas"] = b["metas_padrao"]

# metas de retenção: a tabela da Luciana (arquivo trancado) vale no lugar das calculadas pela base do painel
if b.get("recorrencia_metas") and b.get("recorrencia"):
    b["recorrencia"][0]["metas"] = b["recorrencia_metas"]

MAIN = ("Passaporte", "Avulso Réveillon", "Combo 31/12 + 02/01")
prod = {r["produto"]: r["qtd"] for r in b.get("vendas_produto", [])}
problemas = []
m = b.get("metas") or {}
for k in ("ingressos", "receita", "ticket_medio"):
    if not m.get(k): problemas.append(f"meta '{k}' vazia (segredo PAINEL_METAS e metas_padrao)")
for p in MAIN:
    if not prod.get(p): problemas.append(f"nenhum ingresso de '{p}' (nome do ingresso mudou na Shotgun?)")
for k in ("vendas_dia", "vendas_socio", "vendas_embaixador", "lotes", "vendas_lote", "embaixadores_socio", "anuncios_meta"):
    if not b.get(k): problemas.append(f"'{k}' veio vazio")
if b["_info"].get("tickets_validos", 0) < 100: problemas.append("menos de 100 ingressos válidos (falha ao baixar da Shotgun?)")
if problemas:
    print("PAINEL NÃO ATUALIZADO. Problemas encontrados:\n- " + "\n- ".join(problemas), file=sys.stderr)
    sys.exit(1)

json.dump(b, open(f"{out}/bundle.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(list(b), os.path.getsize(f"{out}/bundle.json"))
