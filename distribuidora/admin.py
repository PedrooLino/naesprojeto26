from django.contrib import admin

from .models import Alimento, CentroDistribuicao, Fabricante, Fornecedor, ProdutoDiverso


@admin.register(Fabricante)
class FabricanteAdmin(admin.ModelAdmin):
    list_display = ['nome', 'ativo', 'cadastrado_por', 'cadastrado_em']
    list_select_related = ['cadastrado_por']
    search_fields = ['nome']


@admin.register(Fornecedor)
class FornecedorAdmin(admin.ModelAdmin):
    list_display = ['nome', 'cnpj', 'ativo', 'cadastrado_por']
    list_select_related = ['cadastrado_por']
    search_fields = ['nome', 'cnpj']


@admin.register(Alimento)
class AlimentoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'categoria', 'lote', 'quantidade', 'unidade', 'data_validade',
                    'refrigerado', 'fabricante', 'cadastrado_por']
    list_select_related = ['fabricante', 'cadastrado_por']
    list_filter = ['categoria', 'refrigerado']
    search_fields = ['nome', 'lote']


@admin.register(ProdutoDiverso)
class ProdutoDiversoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'categoria', 'preco', 'quantidade', 'ativo', 'cadastrado_por']
    list_select_related = ['cadastrado_por']
    search_fields = ['nome', 'categoria']


@admin.register(CentroDistribuicao)
class CentroDistribuicaoAdmin(admin.ModelAdmin):
    list_display = ['responsavel', 'cidade', 'estado', 'cnpj', 'cadastrado_por']
    list_select_related = ['cadastrado_por']
