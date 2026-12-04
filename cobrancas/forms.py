from django import forms
from django.core.exceptions import ValidationError


class CobrancaForm(forms.Form):
    cooperado = forms.ChoiceField(label="Cooperado")
    nome = forms.CharField(label="Nome da cobrança", max_length=120)
    descricao = forms.CharField(label="Descrição", required=False, widget=forms.Textarea)
    recorrencia = forms.ChoiceField(
        label="Recorrência",
        choices=(
            ("unica", "Única"),
            ("parcelada", "Parcelada"),
            ("recorrente", "Recorrente"),
        ),
    )
    valor = forms.DecimalField(
        label="Valor (R$)", min_value=0.01, decimal_places=2,
        max_digits=12, widget=forms.NumberInput(attrs={"step": "0.01"}),
    )
    numero_parcelas = forms.IntegerField(
        label="Número de parcelas", required=False, min_value=1,
        widget=forms.NumberInput(attrs={"min": "1"}),
    )
    intervalo = forms.IntegerField(
        label="Intervalo entre parcelas (dias)", min_value=0,
        widget=forms.NumberInput(attrs={"min": "0"}),
    )
    data_lancamento = forms.DateField(
        label="Data de lançamento",
        widget=forms.DateInput(attrs={"type": "text", "placeholder": "AAAA-MM-DD"}),
    )
    primeiro_vencimento = forms.DateField(
        label="Data do primeiro vencimento", required=False,
        widget=forms.DateInput(attrs={"type": "text", "placeholder": "AAAA-MM-DD"}),
    )
    tipo_juros = forms.ChoiceField(
        label="Tipo de juros", required=False,
        choices=(("", "Sem juros"), ("simples", "Simples"), ("composto", "Composto")),
    )
    taxa_juros = forms.DecimalField(
        label="Taxa de juros (%)", required=False, min_value=0,
        max_value=100, decimal_places=2, max_digits=5,
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "0", "max": "100"}),
    )

    def __init__(self, *args, cooperados=(), **kwargs):
        super().__init__(*args, **kwargs)
        ativos = [cooperado for cooperado in cooperados if cooperado["ativo"]]
        self.fields["cooperado"].choices = [
            ("", "Selecione um cooperado")
        ] + [(str(item["id"]), item["nome"]) for item in ativos]

    def clean(self):
        dados = super().clean()
        recorrencia = dados.get("recorrencia")
        if recorrencia == "unica":
            dados["numero_parcelas"] = 1
            dados["intervalo"] = 0
        elif recorrencia == "recorrente":
            dados["numero_parcelas"] = 1
        elif recorrencia == "parcelada" and not dados.get("numero_parcelas"):
            self.add_error("numero_parcelas", "Informe o número de parcelas.")

        primeiro_vencimento = dados.get("primeiro_vencimento")
        if not primeiro_vencimento and dados.get("data_lancamento"):
            dados["primeiro_vencimento"] = dados["data_lancamento"]

        taxa = dados.get("taxa_juros")
        if taxa is not None and not 0 < taxa < 100:
            self.add_error("taxa_juros", ValidationError("A taxa deve ser maior que 0% e menor que 100%."))
        return dados
