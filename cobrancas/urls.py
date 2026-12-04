from django.urls import path

from . import views

app_name = "cobrancas"

urlpatterns = [
    path("", views.listar_cobrancas, name="listar"),
    path("nova/", views.cadastrar_cobranca, name="cadastrar"),
    path("<int:cobranca_id>/", views.detalhe_cobranca, name="detalhe"),
]
