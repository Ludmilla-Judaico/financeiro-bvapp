from datetime import date

from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import CobrancaForm
from .storage import (
    construir_cobranca,
    formatar_moeda,
    ler_dados,
    salvar_dados,
)


def listar_cobrancas(request):
    dados = ler_dados()
    termo = request.GET.get("q", "").strip().casefold()
    cobrancas = [
        cobranca for cobranca in dados["cobrancas"]
        if termo == ""
        or termo in cobranca["nome"].casefold()
        or termo in cobranca["cooperado"].casefold()
    ]
    for cobranca in cobrancas:
        cobranca["valor_formatado"] = formatar_moeda(cobranca["valor"])
    return render(request, "cobrancas/lista.html", {
        "cobrancas": cobrancas,
        "termo": request.GET.get("q", ""),
    })


def cadastrar_cobranca(request):
    dados = ler_dados()
    form = CobrancaForm(
        request.POST or None,
        cooperados=dados["cooperados"],
    )

    if request.method == "POST" and form.is_valid():
        cobranca = construir_cobranca(
            form.cleaned_data,
            dados["cooperados"],
            dados["proximo_id"],
        )
        dados["cobrancas"].append(cobranca)
        dados["proximo_id"] += 1
        salvar_dados(dados)
        return redirect(f"{reverse('cobrancas:cadastrar')}?salvo=1")

    return render(request, "cobrancas/formulario-cadastro.html", {
        "form": form,
        "salvo": request.GET.get("salvo") == "1",
    })


def detalhe_cobranca(request, cobranca_id):
    dados = ler_dados()
    cobranca = next(
        (item for item in dados["cobrancas"] if item["id"] == cobranca_id),
        None,
    )
    if cobranca is None:
        raise Http404("Cobrança não encontrada.")

    cobranca["valor_formatado"] = formatar_moeda(cobranca["valor"])
    cobranca["data_lancamento_formatada"] = date.fromisoformat(
        cobranca["data_lancamento"]
    ).strftime("%d/%m/%Y")
    for parcela in cobranca["parcelas"]:
        parcela["valor_original_formatado"] = formatar_moeda(parcela["valor_original"])
        parcela["valor_atualizado_formatado"] = formatar_moeda(parcela["valor_atualizado"])
        parcela["vencimento_formatado"] = date.fromisoformat(
            parcela["vencimento"]
        ).strftime("%d/%m/%Y")

    return render(request, "cobrancas/detalhe.html", {"cobranca": cobranca})
