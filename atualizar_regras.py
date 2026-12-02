import json
import os
import re
from datetime import datetime
import urllib.request

ARQUIVO_JSON = "regras-mcmv.json"

def carregar_regras():
    with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_regras(dados):
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def verificar_novas_portarias():
    """
    Consulta feeds públicos do Ministério das Cidades / Agência Gov
    em busca de atualizações recentes nas faixas e tetos do MCMV.
    """
    url_feed = "https://agenciagov.ebc.com.br/noticias/@@search?Subject:list=Minha%20Casa%2C%20Minha%20Vida"
    try:
        req = urllib.request.Request(url_feed, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
            return html
    except Exception as e:
        print(f"Aviso ao consultar fonte oficial: {e}")
        return ""

def main():
    regras = carregar_regras()
    hoje = datetime.now().strftime("%Y-%m-%d")
    conteudo = verificar_novas_portarias()

    alterado = False

    # Exemplo de detecção automática de atualização de teto Faixa 3 (ex: R$ 400 mil -> R$ 420 mil)
    match_teto = re.search(r"teto.*?Faixa 3.*?R\$\s*(\d{3})\.000", conteudo, re.IGNORECASE)
    if match_teto:
        novo_teto = int(match_teto.group(1)) * 1000
        if 350000 <= novo_teto <= 600000 and novo_teto != regras["tetosCidades"]["sp_capital"]["tetoFaixa3"]:
            for cidade in regras["tetosCidades"].values():
                cidade["tetoFaixa3"] = novo_teto
            alterado = True

    # Atualiza a data de verificação apenas se houve mudança real nos parâmetros
    if alterado:
        regras["ultimaAtualizacao"] = hoje
        salvar_regras(regras)
        print("Regras atualizadas com sucesso!")
    else:
        print("Nenhuma mudança detectada nas regras da Caixa hoje.")

if __name__ == "__main__":
    main()
