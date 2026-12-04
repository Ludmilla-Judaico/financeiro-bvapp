import json
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from django.conf import settings


ARQUIVO_DADOS = Path(settings.BASE_DIR) / "cobrancas" / "dados.json"


def ler_dados():
    if not ARQUIVO_DADOS.exists():
        return {
            "proximo_id": 1,
            "cooperados": [
                {"id": 1, "nome": "Cooperado ativo", "ativo": True},
                {"id": 2, "nome": "Cooperado inativo", "ativo": False},
            ],
            "cobrancas": [],
        }
    return json.loads(ARQUIVO_DADOS.read_text(encoding="utf-8"))


def salvar_dados(dados):
    ARQUIVO_DADOS.parent.mkdir(parents=True, exist_ok=True)
    temporario = ARQUIVO_DADOS.with_suffix(".tmp")
    temporario.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporario.replace(ARQUIVO_DADOS)


def construir_cobranca(dados_form, cooperados, cobranca_id):
    cooperado = next(
        item for item in cooperados if str(item["id"]) == str(dados_form["cooperado"])
    )
    quantidade = dados_form["numero_parcelas"]
    valor_total = dados_form["valor"].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    centavos_total = int(valor_total * 100)
    base, resto = divmod(centavos_total, quantidade)
    primeiro_vencimento = dados_form["primeiro_vencimento"]
    parcelas = []

    for indice in range(quantidade):
        centavos = base + (resto if indice == quantidade - 1 else 0)
        vencimento = primeiro_vencimento + timedelta(
            days=dados_form["intervalo"] * indice
        )
        parcelas.append({
            "numero": indice + 1,
            "valor_original": f"{Decimal(centavos) / 100:.2f}",
            "valor_atualizado": f"{Decimal(centavos) / 100:.2f}",
            "status": "Aberta",
            "vencimento": vencimento.isoformat(),
        })

    return {
        "id": cobranca_id,
        "cooperado_id": cooperado["id"],
        "cooperado": cooperado["nome"],
        "nome": dados_form["nome"].strip(),
        "descricao": dados_form.get("descricao", "").strip(),
        "recorrencia": dados_form["recorrencia"],
        "valor": f"{valor_total:.2f}",
        "numero_parcelas": quantidade,
        "intervalo": dados_form["intervalo"],
        "data_lancamento": dados_form["data_lancamento"].isoformat(),
        "primeiro_vencimento": primeiro_vencimento.isoformat(),
        "tipo_juros": dados_form.get("tipo_juros", ""),
        "taxa_juros": str(dados_form.get("taxa_juros") or ""),
        "status": "Ativa",
        "parcelas": parcelas,
    }


def formatar_moeda(valor):
    quantizado = Decimal(str(valor)).quantize(Decimal("0.01"))
    return f"{quantizado:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def data_iso(valor):
    return date.fromisoformat(valor)
