from django.contrib.auth.models import Group, User
from django.db import models


class CentroDistribuicao(models.Model):
    """Unidade (CD / filial) da distribuidora. Cada CD pode ter seu grupo de acesso."""
    responsavel = models.CharField('responsável', max_length=150)
    cidade = models.CharField(max_length=80)
    estado = models.CharField('UF', max_length=2)
    cnpj = models.CharField(max_length=18, blank=True)
    endereco = models.CharField('endereço', max_length=250, blank=True)
    grupo = models.OneToOneField(Group, on_delete=models.PROTECT, null=True, blank=True)
    cadastrado_em = models.DateTimeField(auto_now_add=True)
    cadastrado_por = models.ForeignKey(User, on_delete=models.PROTECT)

    class Meta:
        verbose_name = 'centro de distribuição'
        verbose_name_plural = 'centros de distribuição'

    def __str__(self):
        return f"CD - {self.cidade} ({self.estado})"


class RegistroDoUsuario(models.Model):
    """Campos comuns: a que CD pertence e quem cadastrou (dono do registro)."""
    centro = models.ForeignKey(
        CentroDistribuicao, on_delete=models.PROTECT, null=True, blank=True,
        verbose_name='centro de distribuição')
    cadastrado_em = models.DateTimeField(auto_now_add=True)
    cadastrado_por = models.ForeignKey(User, on_delete=models.PROTECT)

    class Meta:
        abstract = True


class Fabricante(RegistroDoUsuario):
    """Indústria / marca que produz o alimento."""
    nome = models.CharField(max_length=120)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'fabricante'
        verbose_name_plural = 'fabricantes'

    def __str__(self):
        return self.nome


class Fornecedor(RegistroDoUsuario):
    """Quem vende a mercadoria para a distribuidora (produtor, atacadista, indústria)."""
    nome = models.CharField(max_length=120)
    cnpj = models.CharField(max_length=18, blank=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'fornecedor'
        verbose_name_plural = 'fornecedores'

    def __str__(self):
        return self.nome


class Alimento(RegistroDoUsuario):
    class Categoria(models.TextChoices):
        GRAOS = 'graos', 'Grãos e cereais'
        LATICINIOS = 'laticinios', 'Laticínios'
        CARNES = 'carnes', 'Carnes e embutidos'
        HORTIFRUTI = 'hortifruti', 'Hortifrúti'
        BEBIDAS = 'bebidas', 'Bebidas'
        CONGELADOS = 'congelados', 'Congelados'
        MERCEARIA = 'mercearia', 'Mercearia'
        OUTROS = 'outros', 'Outros'

    class Unidade(models.TextChoices):
        UN = 'un', 'Unidade'
        KG = 'kg', 'Quilo'
        L = 'l', 'Litro'
        CX = 'cx', 'Caixa'
        FD = 'fd', 'Fardo'

    nome = models.CharField(max_length=200)
    categoria = models.CharField(max_length=20, choices=Categoria.choices, default=Categoria.MERCEARIA)
    lote = models.CharField(max_length=50)
    quantidade = models.PositiveIntegerField(default=0)
    unidade = models.CharField(max_length=2, choices=Unidade.choices, default=Unidade.UN)
    preco = models.DecimalField('preço de venda', max_digits=10, decimal_places=2)
    data_validade = models.DateField('data de validade')
    refrigerado = models.BooleanField('requer refrigeração', default=False)
    fabricante = models.ForeignKey(Fabricante, on_delete=models.PROTECT)
    fornecedor = models.ForeignKey(Fornecedor, on_delete=models.PROTECT)

    class Meta:
        verbose_name = 'alimento'
        verbose_name_plural = 'alimentos'

    def __str__(self):
        return self.nome


class ProdutoDiverso(RegistroDoUsuario):
    """Itens que não são alimento: embalagens, descartáveis, limpeza."""
    nome = models.CharField(max_length=200)
    categoria = models.CharField(max_length=80, blank=True)
    preco = models.DecimalField('preço', max_digits=10, decimal_places=2)
    quantidade = models.IntegerField(default=0)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'produto'
        verbose_name_plural = 'produtos diversos'

    def __str__(self):
        return self.nome
