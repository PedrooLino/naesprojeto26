from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("fabricante/",                  views.FabricanteList.as_view(),   name="fabricante_listar"),
    path("fabricante/novo/",             views.FabricanteCreate.as_view(), name="fabricante_novo"),
    path("fabricante/<int:pk>/editar/",  views.FabricanteUpdate.as_view(), name="fabricante_editar"),
    path("fabricante/<int:pk>/excluir/", views.FabricanteDelete.as_view(), name="fabricante_excluir"),
    path("fabricante/<int:pk>/",         views.FabricanteDetail.as_view(), name="fabricante_detalhe"),

    path("fornecedor/",                  views.FornecedorList.as_view(),   name="fornecedor_listar"),
    path("fornecedor/novo/",             views.FornecedorCreate.as_view(), name="fornecedor_novo"),
    path("fornecedor/<int:pk>/editar/",  views.FornecedorUpdate.as_view(), name="fornecedor_editar"),
    path("fornecedor/<int:pk>/excluir/", views.FornecedorDelete.as_view(), name="fornecedor_excluir"),
    path("fornecedor/<int:pk>/",         views.FornecedorDetail.as_view(), name="fornecedor_detalhe"),

    path("alimento/",                  views.AlimentoList.as_view(),   name="alimento_listar"),
    path("alimento/novo/",             views.AlimentoCreate.as_view(), name="alimento_novo"),
    path("alimento/<int:pk>/editar/",  views.AlimentoUpdate.as_view(), name="alimento_editar"),
    path("alimento/<int:pk>/excluir/", views.AlimentoDelete.as_view(), name="alimento_excluir"),
    path("alimento/<int:pk>/",         views.AlimentoDetail.as_view(), name="alimento_detalhe"),

    path("produto/",                  views.ProdutoDiversoList.as_view(),   name="produto_listar"),
    path("produto/novo/",             views.ProdutoDiversoCreate.as_view(), name="produto_novo"),
    path("produto/<int:pk>/editar/",  views.ProdutoDiversoUpdate.as_view(), name="produto_editar"),
    path("produto/<int:pk>/excluir/", views.ProdutoDiversoDelete.as_view(), name="produto_excluir"),
    path("produto/<int:pk>/",         views.ProdutoDiversoDetail.as_view(), name="produto_detalhe"),

    path("centro/",                  views.CentroList.as_view(),   name="centro_listar"),
    path("centro/novo/",             views.CentroCreate.as_view(), name="centro_novo"),
    path("centro/<int:pk>/editar/",  views.CentroUpdate.as_view(), name="centro_editar"),
    path("centro/<int:pk>/excluir/", views.CentroDelete.as_view(), name="centro_excluir"),
    path("centro/<int:pk>/",         views.CentroDetail.as_view(), name="centro_detalhe"),

    path("usuario/",                  views.UsuarioList.as_view(),   name="usuario_listar"),
    path("usuario/novo/",             views.UsuarioCreate.as_view(), name="usuario_novo"),
    path("usuario/<int:pk>/editar/",  views.UsuarioUpdate.as_view(), name="usuario_editar"),
    path("usuario/<int:pk>/excluir/", views.UsuarioDelete.as_view(), name="usuario_excluir"),
    path("usuario/<int:pk>/",         views.UsuarioDetail.as_view(), name="usuario_detalhe"),

    path("grupo/",                  views.GrupoList.as_view(),   name="grupo_listar"),
    path("grupo/novo/",             views.GrupoCreate.as_view(), name="grupo_novo"),
    path("grupo/<int:pk>/editar/",  views.GrupoUpdate.as_view(), name="grupo_editar"),
    path("grupo/<int:pk>/excluir/", views.GrupoDelete.as_view(), name="grupo_excluir"),
    path("grupo/<int:pk>/",         views.GrupoDetail.as_view(), name="grupo_detalhe"),
]
