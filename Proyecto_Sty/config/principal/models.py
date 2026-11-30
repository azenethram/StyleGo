
from typing import ClassVar

from django.db import models

# ==========================================================
# MODELO DE CATEGORÍAS
# ==========================================================

class Categoria(models.Model):

    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = "categorias"
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"


# ==========================================================
# MODELO DE PRODUCTOS
# ==========================================================

class Producto(models.Model):

    DEPARTAMENTOS: ClassVar[tuple[tuple[str, str], ...]] = (
        ("unisex", "Unisex"),
        ("mujer", "Mujer"),
        ("hombre", "Hombre"),
    )

    nombre = models.CharField(max_length=150)

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="productos"
    )

    departamento = models.CharField(
        max_length=20,
        choices=DEPARTAMENTOS,
        default="unisex"
    )

    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    imagen = models.URLField(max_length=500, blank=True)
    icono = models.CharField(max_length=20, blank=True)
    tono = models.CharField(max_length=50, blank=True)
    etiqueta = models.CharField(max_length=100, blank=True)

    tallas = models.JSONField(default=list, blank=True)
    color = models.CharField(max_length=50, blank=True)

    disponible = models.BooleanField(default=True)
    existencia = models.PositiveIntegerField(default=0)
    descuento = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = "productos"
        verbose_name = "Producto"
        verbose_name_plural = "Productos"


# ==========================================================
# MODELO DE PEDIDOS
# ==========================================================

class Pedido(models.Model):

    ESTADOS: ClassVar[tuple[tuple[str, str], ...]] = (
        ("pendiente", "Pendiente"),
        ("confirmado", "Confirmado"),
        ("preparando", "Preparando"),
        ("enviado", "Enviado"),
        ("entregado", "Entregado"),
        ("cancelado", "Cancelado"),
    )

    nombre_cliente = models.CharField(max_length=150)
    correo = models.EmailField()
    telefono = models.CharField(max_length=20)
    direccion = models.CharField(max_length=250)
    ciudad = models.CharField(max_length=100)
    codigo_postal = models.CharField(max_length=10)

    metodo_pago = models.CharField(
        max_length=50,
        default="Por definir"
    )

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    descuento = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    envio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=99
    )

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default="pendiente"
    )

    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pedido #{self.id} - {self.nombre_cliente}"

    class Meta:
        db_table = "pedidos"
        ordering = ("-fecha",)
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"


# ==========================================================
# MODELO DE DETALLES DE PEDIDO
# ==========================================================

class DetallePedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="detalles"
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="detalles_pedido"
    )

    nombre_producto = models.CharField(max_length=150)

    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    talla = models.CharField(max_length=20)

    cantidad = models.PositiveIntegerField(default=1)

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return (
            f"{self.nombre_producto} - "
            f"Pedido #{self.pedido_id}"
        )

    class Meta:
        db_table = "detalles_pedido"
        verbose_name = "Detalle de pedido"
        verbose_name_plural = "Detalles de pedidos"

# ==========================================================
# MENSAJES DE CONTACTO
# ==========================================================

class MensajeContacto(models.Model):
    nombre = models.CharField(max_length=150)
    correo = models.EmailField()
    asunto = models.CharField(max_length=100)
    mensaje = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} - {self.asunto}"

    class Meta:
        db_table = "mensajes_contacto"
        ordering = ("-fecha",)
        verbose_name = "Mensaje de contacto"
        verbose_name_plural = "Mensajes de contacto"