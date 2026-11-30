
from django.urls import path

from principal import views

urlpatterns = [
    # INICIO
    path("", views.home, name="home"),

    # CATÁLOGO
    path("productos/", views.productos, name="productos"),
    path("categorias/", views.categorias, name="categorias"),
    path(
        "producto/<int:producto_id>/",
        views.detalle,
        name="detalle"
    ),

    # CARRITO
    path("carrito/", views.carrito, name="carrito"),
    path(
        "agregar-carrito/<int:producto_id>/",
        views.agregar_carrito,
        name="agregar_carrito"
    ),
    path(
        "confirmacion/",
        views.confirmacion,
        name="confirmacion"
    ),

    # INFORMACIÓN
    path("nosotros/", views.nosotros, name="nosotros"),
    path("contacto/", views.contacto, name="contacto"),

    # CUENTAS
    path("login/", views.login_vista, name="login"),
    path("registro/", views.registro, name="registro"),
    path(
        "cerrar-sesion/",
        views.cerrar_sesion,
        name="cerrar_sesion"
    ),

    # ADMINISTRACIÓN
    path("panel/", views.panel, name="panel"),
    path(
        "gestionar-productos/",
        views.gestionar_productos,
        name="gestionar_productos"
    ),
    path("pedidos/", views.pedidos, name="pedidos"),
    path(
        "actualizar-estado-pedido/<int:pedido_id>/",
        views.actualizar_estado_pedido,
        name="actualizar_estado_pedido"
    ),
    path("clientes/", views.clientes, name="clientes"),
    path("proveedores/", views.proveedores, name="proveedores"),
    path(
        "mensajes-contacto/",
        views.ver_mensajes,
        name="mensajes_contacto"
    ),
]
