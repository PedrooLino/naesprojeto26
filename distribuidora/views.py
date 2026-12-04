"""Views do sistema da distribuidora de alimentos (dashboard e CRUDs).

Segurança por dono: Fabricante, Fornecedor, Alimento, Produto Diverso e
Centro de Distribuição pertencem a quem os cadastrou (``cadastrado_por``).
A fronteira é o ``get_queryset()`` filtrado pelo usuário logado
(``DonoQuerysetMixin``): registro de outra pessoa dá 404 em detalhe, edição e
exclusão, e não aparece nas listagens — inclusive para staff.

Mensagens: toda criação, alteração e exclusão usa o framework de mensagens
(``MensagemCrudMixin``); exclusão bloqueada por registros ligados (PROTECT)
vira ``messages.error`` em vez de erro 500.
"""
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import Group, User
from django.db.models import Count, ProtectedError
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from django_filters.views import FilterView

from .filters import (DIAS_A_VENCER, AlimentoFilter, CentroDistribuicaoFilter, FabricanteFilter,
                      FornecedorFilter, ProdutoDiversoFilter)
from .forms import (AlimentoForm, CentroDistribuicaoForm, FabricanteForm, FormDoUsuario,
                    FornecedorForm, GrupoForm, ProdutoDiversoForm, UsuarioForm, UsuarioUpdateForm)
from .models import Alimento, CentroDistribuicao, Fabricante, Fornecedor, ProdutoDiverso
from .permissoes import AdminRequiredMixin


# ── Dashboard ────────────────────────────────────────────────────────────────

@login_required(login_url='/login/')
def dashboard(request):
    hoje = timezone.localdate()
    meus_alimentos = Alimento.objects.filter(cadastrado_por=request.user)

    return render(request, 'website/dashboard.html', {
        'total_alim': meus_alimentos.count(),
        'total_prod': ProdutoDiverso.objects.filter(cadastrado_por=request.user).count(),
        'total_fab':  Fabricante.objects.filter(cadastrado_por=request.user).count(),
        'total_forn': Fornecedor.objects.filter(cadastrado_por=request.user).count(),
        'total_refrigerados': meus_alimentos.filter(refrigerado=True).count(),
        # select_related: a tabela mostra o fabricante de cada alimento;
        # sem ele seria 1 consulta extra por linha (N+1).
        'alimentos_alerta': (
            meus_alimentos.select_related('fabricante')
            .filter(data_validade__lte=hoje + timedelta(days=DIAS_A_VENCER))
            .order_by('data_validade')[:5]
        ),
        'dias_a_vencer': DIAS_A_VENCER,
        'hoje': hoje,
    })


# ── Mixins ───────────────────────────────────────────────────────────────────

class DonoQuerysetMixin(LoginRequiredMixin):
    """Só os registros do usuário logado (404 para os dos outros)."""
    login_url = '/login/'
    relacionados = ()  # nomes para select_related (evita N+1 nas tabelas)

    def get_queryset(self):
        qs = super().get_queryset().filter(cadastrado_por=self.request.user)
        if self.relacionados:
            qs = qs.select_related(*self.relacionados)
        return qs


class FormComUsuarioMixin:
    """Entrega o usuário logado ao form (FKs limitadas aos registros dele)."""

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if issubclass(self.get_form_class(), FormDoUsuario):
            kwargs['usuario'] = self.request.user
        return kwargs


class MensagemCrudMixin:
    """Mensagem de sucesso no cadastro, na alteração e na exclusão."""
    acao = ''        # 'cadastrad', 'atualizad', 'excluíd'
    genero = 'o'     # 'o' ou 'a' (ex.: "Categoria ... excluída")

    def get_success_message(self):
        nome = self.model._meta.verbose_name.capitalize()
        return f'{nome} "{self.object}" {self.acao}{self.genero} com sucesso.'

    def form_valid(self, form):
        resposta = super().form_valid(form)
        messages.success(self.request, self.get_success_message())
        return resposta


class DetalheMixin:
    """Monta a lista (rótulo, valor) dos campos para o template detalhe.html."""
    url_base = ''
    campos_ocultos = ('id', 'password')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        obj = self.object
        campos = []
        for campo in obj._meta.fields:
            if campo.name in self.campos_ocultos:
                continue
            if campo.choices:
                valor = getattr(obj, f'get_{campo.name}_display')()
            else:
                valor = getattr(obj, campo.name)
            campos.append((campo.verbose_name, valor))
        ctx.update(
            campos=campos,
            nome_modelo=obj._meta.verbose_name,
            nome_plural=obj._meta.verbose_name_plural,
            url_listar=reverse(f'{self.url_base}_listar'),
            url_editar=reverse(f'{self.url_base}_editar', args=[obj.pk]),
            url_excluir=reverse(f'{self.url_base}_excluir', args=[obj.pk]),
        )
        return ctx


# ── Bases genéricas dos CRUDs por dono ───────────────────────────────────────

class DonoListView(DonoQuerysetMixin, FilterView):
    """Lista com django-filter + paginação (website/_paginacao.html)."""
    paginate_by = 10
    ordering = ['-cadastrado_em']


class DonoDetailView(DonoQuerysetMixin, DetalheMixin, DetailView):
    template_name = 'website/detalhe.html'


class DonoCreateView(LoginRequiredMixin, FormComUsuarioMixin, MensagemCrudMixin, CreateView):
    login_url = '/login/'
    template_name = 'website/form.html'
    acao = 'cadastrad'

    def form_valid(self, form):
        form.instance.cadastrado_por = self.request.user
        return super().form_valid(form)


class DonoUpdateView(DonoQuerysetMixin, FormComUsuarioMixin, MensagemCrudMixin, UpdateView):
    template_name = 'website/form.html'
    acao = 'atualizad'


class DonoDeleteView(DonoQuerysetMixin, MensagemCrudMixin, DeleteView):
    template_name = 'website/form.html'
    acao = 'excluíd'

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request,
                f'Não foi possível excluir "{self.object}": existem outros cadastros ligados a ele(a).')
            return redirect(self.get_success_url())


# ── Fabricante ───────────────────────────────────────────────────────────────

class FabricanteList(DonoListView):
    model = Fabricante
    filterset_class = FabricanteFilter
    template_name = 'website/fabricante.html'
    context_object_name = 'fabs'


class FabricanteDetail(DonoDetailView):
    model = Fabricante
    url_base = 'fabricante'


class FabricanteCreate(DonoCreateView):
    model = Fabricante
    form_class = FabricanteForm
    success_url = reverse_lazy('fabricante_listar')
    extra_context = {'titulo': 'Novo Fabricante', 'botao': 'Criar Fabricante'}


class FabricanteUpdate(DonoUpdateView):
    model = Fabricante
    form_class = FabricanteForm
    success_url = reverse_lazy('fabricante_listar')
    extra_context = {'titulo': 'Editar Fabricante', 'botao': 'Salvar Alterações'}


class FabricanteDelete(DonoDeleteView):
    model = Fabricante
    success_url = reverse_lazy('fabricante_listar')
    extra_context = {'titulo': 'Excluir Fabricante', 'botao': 'Sim, excluir!'}


# ── Fornecedor ───────────────────────────────────────────────────────────────

class FornecedorList(DonoListView):
    model = Fornecedor
    filterset_class = FornecedorFilter
    template_name = 'website/fornecedor.html'
    context_object_name = 'forns'


class FornecedorDetail(DonoDetailView):
    model = Fornecedor
    url_base = 'fornecedor'


class FornecedorCreate(DonoCreateView):
    model = Fornecedor
    form_class = FornecedorForm
    success_url = reverse_lazy('fornecedor_listar')
    extra_context = {'titulo': 'Novo Fornecedor', 'botao': 'Criar Fornecedor'}


class FornecedorUpdate(DonoUpdateView):
    model = Fornecedor
    form_class = FornecedorForm
    success_url = reverse_lazy('fornecedor_listar')
    extra_context = {'titulo': 'Editar Fornecedor', 'botao': 'Salvar Alterações'}


class FornecedorDelete(DonoDeleteView):
    model = Fornecedor
    success_url = reverse_lazy('fornecedor_listar')
    extra_context = {'titulo': 'Excluir Fornecedor', 'botao': 'Sim, excluir!'}


# ── Alimento ─────────────────────────────────────────────────────────────────

class AlimentoList(DonoListView):
    model = Alimento
    filterset_class = AlimentoFilter
    template_name = 'website/alimento.html'
    context_object_name = 'alimentos'
    # A tabela mostra o fabricante: sem select_related seria 1 query por linha.
    relacionados = ('fabricante', 'fornecedor')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['hoje'] = timezone.localdate()
        ctx['dias_a_vencer'] = DIAS_A_VENCER
        return ctx


class AlimentoDetail(DonoDetailView):
    model = Alimento
    url_base = 'alimento'
    relacionados = ('fabricante', 'fornecedor', 'cadastrado_por')


class AlimentoCreate(DonoCreateView):
    model = Alimento
    form_class = AlimentoForm
    success_url = reverse_lazy('alimento_listar')
    extra_context = {'titulo': 'Novo Alimento', 'botao': 'Criar Alimento', 'largura': 8}


class AlimentoUpdate(DonoUpdateView):
    model = Alimento
    form_class = AlimentoForm
    success_url = reverse_lazy('alimento_listar')
    extra_context = {'titulo': 'Editar Alimento', 'botao': 'Salvar Alterações', 'largura': 8}


class AlimentoDelete(DonoDeleteView):
    model = Alimento
    success_url = reverse_lazy('alimento_listar')
    extra_context = {'titulo': 'Excluir Alimento', 'botao': 'Sim, excluir!'}


# ── Produto Diverso (embalagens, descartáveis, limpeza) ──────────────────────

class ProdutoDiversoList(DonoListView):
    model = ProdutoDiverso
    filterset_class = ProdutoDiversoFilter
    template_name = 'website/produto.html'
    context_object_name = 'prods'


class ProdutoDiversoDetail(DonoDetailView):
    model = ProdutoDiverso
    url_base = 'produto'


class ProdutoDiversoCreate(DonoCreateView):
    model = ProdutoDiverso
    form_class = ProdutoDiversoForm
    success_url = reverse_lazy('produto_listar')
    extra_context = {'titulo': 'Novo Produto', 'botao': 'Criar Produto'}


class ProdutoDiversoUpdate(DonoUpdateView):
    model = ProdutoDiverso
    form_class = ProdutoDiversoForm
    success_url = reverse_lazy('produto_listar')
    extra_context = {'titulo': 'Editar Produto', 'botao': 'Salvar Alterações'}


class ProdutoDiversoDelete(DonoDeleteView):
    model = ProdutoDiverso
    success_url = reverse_lazy('produto_listar')
    extra_context = {'titulo': 'Excluir Produto', 'botao': 'Sim, excluir!'}


# ── Centros de Distribuição ──────────────────────────────────────────────────

class CentroList(DonoListView):
    model = CentroDistribuicao
    filterset_class = CentroDistribuicaoFilter
    template_name = 'website/centro.html'
    context_object_name = 'centros'
    relacionados = ('grupo',)


class CentroDetail(DonoDetailView):
    model = CentroDistribuicao
    url_base = 'centro'
    relacionados = ('grupo', 'cadastrado_por')


class CentroCreate(DonoCreateView):
    model = CentroDistribuicao
    form_class = CentroDistribuicaoForm
    success_url = reverse_lazy('centro_listar')
    extra_context = {'titulo': 'Novo Centro de Distribuição', 'botao': 'Criar Centro'}


class CentroUpdate(DonoUpdateView):
    model = CentroDistribuicao
    form_class = CentroDistribuicaoForm
    success_url = reverse_lazy('centro_listar')
    extra_context = {'titulo': 'Editar Centro de Distribuição', 'botao': 'Salvar Alterações'}


class CentroDelete(DonoDeleteView):
    model = CentroDistribuicao
    success_url = reverse_lazy('centro_listar')
    extra_context = {'titulo': 'Excluir Centro de Distribuição', 'botao': 'Sim, excluir!'}


# ── Usuários (somente gerentes) ──────────────────────────────────────────────

class UsuarioList(AdminRequiredMixin, ListView):
    model = User
    template_name = 'website/usuario.html'
    context_object_name = 'usuarios'
    paginate_by = 10

    def get_queryset(self):
        # prefetch_related: a tabela mostra os grupos de cada usuário.
        return User.objects.prefetch_related('groups').order_by('username')


class UsuarioDetail(AdminRequiredMixin, DetalheMixin, DetailView):
    model = User
    template_name = 'website/detalhe.html'
    url_base = 'usuario'


class UsuarioCreate(AdminRequiredMixin, MensagemCrudMixin, CreateView):
    model = User
    form_class = UsuarioForm
    template_name = 'website/form.html'
    success_url = reverse_lazy('usuario_listar')
    acao = 'cadastrad'
    extra_context = {'titulo': 'Novo Usuário', 'botao': 'Criar Usuário'}


class UsuarioUpdate(AdminRequiredMixin, MensagemCrudMixin, UpdateView):
    model = User
    form_class = UsuarioUpdateForm
    template_name = 'website/form.html'
    success_url = reverse_lazy('usuario_listar')
    acao = 'atualizad'
    extra_context = {'titulo': 'Editar Usuário', 'botao': 'Salvar Alterações'}


class UsuarioDelete(AdminRequiredMixin, MensagemCrudMixin, DeleteView):
    model = User
    template_name = 'website/form.html'
    success_url = reverse_lazy('usuario_listar')
    acao = 'excluíd'
    extra_context = {'titulo': 'Excluir Usuário', 'botao': 'Sim, excluir!'}

    def form_valid(self, form):
        if self.object == self.request.user:
            messages.error(self.request, 'Você não pode excluir o seu próprio usuário.')
            return redirect(self.success_url)
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request,
                f'Não foi possível excluir "{self.object}": o usuário tem cadastros no sistema. '
                'Desative-o em "Editar".')
            return redirect(self.success_url)


# ── Grupos (somente gerentes) ────────────────────────────────────────────────

class GrupoList(AdminRequiredMixin, ListView):
    model = Group
    template_name = 'website/grupo.html'
    context_object_name = 'grupos'
    paginate_by = 10

    def get_queryset(self):
        # annotate: 1 query só, em vez de 1 COUNT por linha (g.user_set.count).
        return Group.objects.annotate(num_membros=Count('user')).order_by('name')


class GrupoDetail(AdminRequiredMixin, DetalheMixin, DetailView):
    model = Group
    template_name = 'website/detalhe.html'
    url_base = 'grupo'


class GrupoCreate(AdminRequiredMixin, MensagemCrudMixin, CreateView):
    model = Group
    form_class = GrupoForm
    template_name = 'website/form.html'
    success_url = reverse_lazy('grupo_listar')
    acao = 'cadastrad'
    extra_context = {'titulo': 'Novo Grupo', 'botao': 'Criar Grupo'}


class GrupoUpdate(AdminRequiredMixin, MensagemCrudMixin, UpdateView):
    model = Group
    form_class = GrupoForm
    template_name = 'website/form.html'
    success_url = reverse_lazy('grupo_listar')
    acao = 'atualizad'
    extra_context = {'titulo': 'Editar Grupo', 'botao': 'Salvar Alterações'}


class GrupoDelete(AdminRequiredMixin, MensagemCrudMixin, DeleteView):
    model = Group
    template_name = 'website/form.html'
    success_url = reverse_lazy('grupo_listar')
    acao = 'excluíd'
    extra_context = {'titulo': 'Excluir Grupo', 'botao': 'Sim, excluir!'}

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request,
                f'Não foi possível excluir "{self.object}": há centros de distribuição ligados a ele.')
            return redirect(self.success_url)
