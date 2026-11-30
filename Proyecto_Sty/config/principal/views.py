from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from principal.models import (
    Categoria,
    DetallePedido,
    MensajeContacto,
    Pedido,
    Producto,
)

# ==========================================================
# CATEGORÍAS PARA PRESENTACIÓN
# ==========================================================

ICONOS_CATEGORIAS = {
    "Playeras": "👕",
    "Sudaderas": "🧥",
    "Pantalones": "👖",
    "Accesorios": "🧢",
    "Blusas": "👚",
    "Vestidos": "👗",
    "Faldas": "🩷",
    "Camisas": "👔",
    "Chamarras": "🧥",
}

TONOS_CATEGORIAS = {
    "Playeras": 1,
    "Sudaderas": 2,
    "Pantalones": 3,
    "Accesorios": 4,
    "Blusas": 2,
    "Vestidos": 3,
    "Faldas": 4,
    "Camisas": 1,
    "Chamarras": 2,
}


# ==========================================================
# PEDIDOS DE EJEMPLO
# ==========================================================

PEDIDOS = [
    {
        "folio": "SG-1024",
        "cliente": "Ana Lucía Torres",
        "fecha": "05/10/2026",
        "total": 1496,
        "estado": "Entregado",
    },
    {
        "folio": "SG-1025",
        "cliente": "Carlos Mendoza",
        "fecha": "06/10/2026",
        "total": 749,
        "estado": "Enviado",
    },
    {
        "folio": "SG-1026",
        "cliente": "Valeria Ruiz",
        "fecha": "07/10/2026",
        "total": 2145,
        "estado": "Preparando",
    },
    {
        "folio": "SG-1027",
        "cliente": "Diego Hernández",
        "fecha": "07/10/2026",
        "total": 299,
        "estado": "Pendiente",
    },
    {
        "folio": "SG-1028",
        "cliente": "Mariana Soto",
        "fecha": "08/10/2026",
        "total": 1248,
        "estado": "Pendiente",
    },
]


# ==========================================================
# CLIENTES DE EJEMPLO
# ==========================================================

CLIENTES = [
    {
        "nombre": "Ana Lucía Torres",
        "correo": "ana.torres@ejemplo.com",
        "ciudad": "Pachuca",
        "pedidos": 5,
        "inicial": "A",
    },
    {
        "nombre": "Carlos Mendoza",
        "correo": "carlos.m@ejemplo.com",
        "ciudad": "Mineral de la Reforma",
        "pedidos": 2,
        "inicial": "C",
    },
    {
        "nombre": "Valeria Ruiz",
        "correo": "vale.ruiz@ejemplo.com",
        "ciudad": "Tulancingo",
        "pedidos": 8,
        "inicial": "V",
    },
    {
        "nombre": "Diego Hernández",
        "correo": "diego.h@ejemplo.com",
        "ciudad": "Pachuca",
        "pedidos": 1,
        "inicial": "D",
    },
    {
        "nombre": "Mariana Soto",
        "correo": "mariana.s@ejemplo.com",
        "ciudad": "Huejutla",
        "pedidos": 3,
        "inicial": "M",
    },
]


# ==========================================================
# MÉTRICAS DE EJEMPLO
# ==========================================================

METRICAS = [
    {
        "titulo": "Ventas del mes",
        "valor": "$48,250",
        "nota": "+12% frente al mes anterior",
    },
    {
        "titulo": "Pedidos nuevos",
        "valor": "37",
        "nota": "9 pendientes de preparar",
    },
    {
        "titulo": "Clientes",
        "valor": "214",
        "nota": "18 registrados esta semana",
    },
    {
        "titulo": "Productos activos",
        "valor": "71",
        "nota": "6 con pocas existencias",
    },
]


# ==========================================================
# PROVEEDORES DE EJEMPLO
# ==========================================================

PROVEEDORES = [
    {
        "nombre": "Moda Textil México",
        "contacto": "Laura Martínez",
        "correo": "ventas@modatextil.com",
        "telefono": "7711234567",
        "productos": "Playeras y blusas",
        "estado": "Activo",
    },
    {
        "nombre": "Urban Fashion Supply",
        "contacto": "Carlos Ramírez",
        "correo": "contacto@urbanfashion.com",
        "telefono": "7712345678",
        "productos": "Sudaderas y chamarras",
        "estado": "Activo",
    },
    {
        "nombre": "Denim Style",
        "contacto": "Mariana López",
        "correo": "pedidos@denimstyle.com",
        "telefono": "7713456789",
        "productos": "Jeans y pantalones",
        "estado": "Activo",
    },
    {
        "nombre": "Accesorios Trend",
        "contacto": "Daniel Torres",
        "correo": "ventas@accesoriostrend.com",
        "telefono": "7714567890",
        "productos": "Bolsos, gorras y mochilas",
        "estado": "Inactivo",
    },
    {
        "nombre": "Elegance Collection",
        "contacto": "Sofía Hernández",
        "correo": "info@elegancecollection.com",
        "telefono": "7715678901",
        "productos": "Vestidos y faldas",
        "estado": "Activo",
    },
]


# ==========================================================
# FUNCIONES AUXILIARES
# ==========================================================

def convertir_precio(valor):
    try:
        precio = int(valor)
        return precio if precio >= 0 else None
    except (TypeError, ValueError):
        return None


def normalizar_talla(talla):
    equivalencias = {
        "S": "CH",
        "CH": "CH",
        "L": "G",
        "G": "G",
        "XL": "XG",
        "XG": "XG",
    }

    talla = str(talla).upper()
    return equivalencias.get(talla, talla)


def obtener_categorias():
    categorias_db = Categoria.objects.filter(
        activa=True
    ).annotate(
        total_productos=Count("productos")
    )

    categorias = []

    for categoria in categorias_db:
        categorias.append({
            "id": categoria.id,
            "nombre": categoria.nombre,
            "descripcion": categoria.descripcion,
            "icono": ICONOS_CATEGORIAS.get(
                categoria.nombre, "🛍️"
            ),
            "tono": TONOS_CATEGORIAS.get(
                categoria.nombre, 1
            ),
            "total": categoria.total_productos,
        })

    return categorias


def obtener_items_carrito(request):
    carrito_sesion = request.session.get("carrito", [])
    items = []

    for elemento in carrito_sesion:
        producto_id = elemento.get(
            "producto_id",
            elemento.get("id")
        )

        producto = Producto.objects.filter(
            id=producto_id,
            activo=True,
        ).first()

        if producto is None:
            continue

        try:
            cantidad = int(elemento.get("cantidad", 1))
        except (ValueError, TypeError):
            continue

        talla = elemento.get("talla", "")

        if cantidad < 1:
            continue

        precio = Decimal(str(producto.precio))
        subtotal = precio * cantidad

        items.append({
            "producto_id": producto.id,
            "nombre": producto.nombre,
            "imagen": producto.imagen,
            "icono": producto.icono,
            "tono": producto.tono,
            "precio": precio,
            "talla": talla,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    return items


def preparar_pedido(pedido):
    return {
        "id": pedido.id,
        "folio": f"SG-{pedido.id:06d}",
        "cliente": pedido.nombre_cliente,
        "fecha": pedido.fecha.strftime("%d/%m/%Y"),
        "total": pedido.total,
        "estado": pedido.get_estado_display(),
        "estado_codigo": pedido.estado,
    }

# ==========================================================
# INICIO
# ==========================================================

def home(request):
    contexto = {
        "categorias": obtener_categorias(),
        "destacados": Producto.objects.filter(
            activo=True
        ).order_by("-id")[:4],
    }

    return render(request, "principal/home.html", contexto)


# ==========================================================
# CATÁLOGO Y FILTROS
# ==========================================================

def productos(request):
    resultados = Producto.objects.filter(
        activo=True
    ).select_related("categoria")

    departamento = request.GET.get(
        "departamento", ""
    ).strip().lower()

    busqueda = request.GET.get("q", "").strip()
    categoria = request.GET.get("categoria", "").strip()
    talla = request.GET.get("talla", "").strip()
    color = request.GET.get("color", "").strip()
    disponibilidad = request.GET.get("disponibilidad", "").strip()
    orden = request.GET.get("orden", "").strip()

    precio_min = convertir_precio(request.GET.get("precio_min"))
    precio_max = convertir_precio(request.GET.get("precio_max"))

    # DEPARTAMENTO
    if departamento in ["mujer", "hombre"]:
        resultados = resultados.filter(
            departamento=departamento
        )

    elif departamento == "ofertas":
        resultados = resultados.filter(
            descuento__gt=0
        )

    # BÚSQUEDA
    if busqueda:
        resultados = resultados.filter(
            Q(nombre__icontains=busqueda)
            | Q(categoria__nombre__icontains=busqueda)
            | Q(descripcion__icontains=busqueda)
            | Q(color__icontains=busqueda)
        )

    # CATEGORÍA
    if categoria:
        resultados = resultados.filter(
            categoria__nombre__iexact=categoria
        )

    # TALLA
    if talla:
        talla_busqueda = normalizar_talla(talla)

        resultados = resultados.filter(
            tallas__contains=[talla_busqueda]
        )

    # COLOR
    if color:
        resultados = resultados.filter(
            color__iexact=color
        )

    # PRECIO MÍNIMO
    if precio_min is not None:
        resultados = resultados.filter(
            precio__gte=precio_min
        )

    # PRECIO MÁXIMO
    if precio_max is not None:
        resultados = resultados.filter(
            precio__lte=precio_max
        )

    # DISPONIBILIDAD
    if disponibilidad == "disponible":
        resultados = resultados.filter(
            disponible=True
        )

    elif disponibilidad == "agotado":
        resultados = resultados.filter(
            disponible=False
        )

    # ORDENAMIENTO
    if orden == "precio_asc":
        resultados = resultados.order_by("precio")

    elif orden == "precio_desc":
        resultados = resultados.order_by("-precio")

    elif orden == "nombre":
        resultados = resultados.order_by("nombre")

    contexto = {
        "productos": resultados,
        "categorias": obtener_categorias(),
        "departamento_actual": departamento,
        "total_productos": resultados.count(),
    }

    return render(request, "principal/productos.html", contexto)


# ==========================================================
# CATEGORÍAS
# ==========================================================

def categorias(request):
    contexto = {
        "categorias": obtener_categorias(),
    }

    return render(request, "principal/categorias.html", contexto)


# ==========================================================
# DETALLE DEL PRODUCTO
# ==========================================================

def detalle(request, producto_id):
    producto = get_object_or_404(
        Producto,
        id=producto_id,
        activo=True,
    )

    relacionados = Producto.objects.filter(
        categoria=producto.categoria,
        activo=True,
    ).exclude(
        id=producto_id
    )[:3]

    contexto = {
        "producto": producto,
        "relacionados": relacionados,
    }

    return render(request, "principal/detalle.html", contexto)


# ==========================================================
# CARRITO
# ==========================================================

def carrito(request):
    carrito_sesion = request.session.get("carrito", [])

    if request.method == "POST":
        accion = request.POST.get("accion", "")
        indice = request.POST.get("indice")

        if accion in ["sumar", "restar", "eliminar"]:
            try:
                indice = int(indice)

                if 0 <= indice < len(carrito_sesion):
                    elemento = carrito_sesion[indice]

                    if accion == "sumar":
                        elemento["cantidad"] = min(
                            int(elemento["cantidad"]) + 1, 20
                        )

                    elif accion == "restar":
                        elemento["cantidad"] = (
                            int(elemento["cantidad"]) - 1
                        )

                        if elemento["cantidad"] <= 0:
                            carrito_sesion.pop(indice)

                    elif accion == "eliminar":
                        carrito_sesion.pop(indice)

            except (ValueError, TypeError, IndexError, KeyError):
                pass

            request.session["carrito"] = carrito_sesion
            request.session.modified = True

        # APLICAR CUPÓN
        elif accion in ["cupon", "aplicar_cupon"]:
            cupon = request.POST.get(
                "cupon", ""
            ).strip().upper()

            if cupon == "STYLEGO10":
                request.session["cupon"] = cupon
                request.session["mensaje_cupon"] = (
                    "Cupón aplicado: 10% de descuento."
                )
            else:
                request.session["cupon"] = ""
                request.session["mensaje_cupon"] = (
                    "El cupón no es válido."
                )

            request.session.modified = True

        # QUITAR CUPÓN
        elif accion == "quitar_cupon":
            request.session["cupon"] = ""
            request.session["mensaje_cupon"] = ""
            request.session.modified = True

        return redirect("carrito")

    items = obtener_items_carrito(request)

    subtotal = sum(
        (item["subtotal"] for item in items),
        Decimal("0.00")
    )

    cupon = request.session.get("cupon", "")

    descuento = (
        subtotal * Decimal("0.10")
        if cupon == "STYLEGO10"
        else Decimal("0.00")
    )

    envio = Decimal("99.00") if items else Decimal("0.00")
    total = subtotal - descuento + envio

    cantidad_total = sum(
        item["cantidad"] for item in items
    )

    contexto = {
        "items": items,
        "subtotal": subtotal,
        "descuento": descuento,
        "envio": envio,
        "total": total,
        "cantidad_total": cantidad_total,
        "cupon": cupon,
        "mensaje_cupon": request.session.get(
            "mensaje_cupon", ""
        ),
    }

    return render(request, "principal/carrito.html", contexto)


# ==========================================================
# CONFIRMACIÓN Y REGISTRO DE PEDIDOS
# ==========================================================

def confirmacion(request):
    items = obtener_items_carrito(request)

    if not items:
        return redirect("carrito")

    subtotal = sum(
        (item["subtotal"] for item in items),
        Decimal("0.00")
    )

    cupon = request.session.get("cupon", "")

    descuento = (
        subtotal * Decimal("0.10")
        if cupon == "STYLEGO10"
        else Decimal("0.00")
    )

    envio = Decimal("99.00")
    total = subtotal - descuento + envio

    if request.method == "POST":
        nombre = request.POST.get(
            "nombre_cliente", ""
        ).strip()

        correo = request.POST.get(
            "correo", ""
        ).strip()

        telefono = request.POST.get(
            "telefono", ""
        ).strip()

        direccion = request.POST.get(
            "direccion", ""
        ).strip()

        ciudad = request.POST.get(
            "ciudad", ""
        ).strip()

        codigo_postal = request.POST.get(
            "codigo_postal", ""
        ).strip()

        metodo_pago = request.POST.get(
            "metodo_pago", ""
        ).strip()

        # VALIDAR CAMPOS
        if not all([
            nombre,
            correo,
            telefono,
            direccion,
            ciudad,
            codigo_postal,
            metodo_pago
        ]):
            contexto = {
                "items": items,
                "subtotal": subtotal,
                "descuento": descuento,
                "envio": envio,
                "total": total,
                "error": "Completa todos los campos para continuar.",
            }

            return render(
                request,
                "principal/confirmacion.html",
                contexto
            )

        # VALIDAR MÉTODO DE PAGO
        metodos_validos = [
            "Efectivo",
            "Transferencia",
            "Pago al recibir",
        ]

        if metodo_pago not in metodos_validos:
            contexto = {
                "items": items,
                "subtotal": subtotal,
                "descuento": descuento,
                "envio": envio,
                "total": total,
                "error": "Selecciona un método de pago válido.",
            }

            return render(
                request,
                "principal/confirmacion.html",
                contexto
            )

        # REGISTRAR PEDIDO Y DETALLES
        with transaction.atomic():

            pedido = Pedido.objects.create(
                nombre_cliente=nombre,
                correo=correo,
                telefono=telefono,
                direccion=direccion,
                ciudad=ciudad,
                codigo_postal=codigo_postal,
                metodo_pago=metodo_pago,
                subtotal=subtotal,
                descuento=descuento,
                envio=envio,
                total=total,
                estado="pendiente",
            )

            for item in items:
                producto = Producto.objects.get(
                    id=item["producto_id"],
                    activo=True,
                )

                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    nombre_producto=item["nombre"],
                    precio_unitario=item["precio"],
                    talla=item["talla"],
                    cantidad=item["cantidad"],
                    subtotal=item["subtotal"],
                )

        # VACIAR CARRITO DESPUÉS DE GUARDAR
        request.session["carrito"] = []
        request.session["cupon"] = ""
        request.session["mensaje_cupon"] = ""
        request.session.modified = True

        contexto = {
            "pedido": pedido,
            "folio": f"SG-{pedido.id:06d}",
            "items": items,
            "subtotal": subtotal,
            "descuento": descuento,
            "envio": envio,
            "total": total,
        }

        return render(
            request,
            "principal/confirmacion.html",
            contexto
        )

    contexto = {
        "items": items,
        "subtotal": subtotal,
        "descuento": descuento,
        "envio": envio,
        "total": total,
    }

    return render(
        request,
        "principal/confirmacion.html",
        contexto
    )


# ==========================================================
# NOSOTROS Y CONTACTO
# ==========================================================

def nosotros(request):
    return render(request, "principal/nosotros.html")


# ==========================================================
# CONTACTO
# ==========================================================

def contacto(request):
    mensaje_exito = ""
    error = ""

    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        correo = request.POST.get("correo", "").strip()
        asunto = request.POST.get("asunto", "").strip()
        mensaje = request.POST.get("mensaje", "").strip()

        if not all([nombre, correo, asunto, mensaje]):
            error = "Completa todos los campos para enviar tu mensaje."

        else:
            MensajeContacto.objects.create(
                nombre=nombre,
                correo=correo,
                asunto=asunto,
                mensaje=mensaje,
            )

            mensaje_exito = "¡Tu mensaje se guardó correctamente!"

    contexto = {
        "mensaje_exito": mensaje_exito,
        "error": error,
    }

    return render(
        request,
        "principal/contacto.html",
        contexto
    )
# ==========================================================
# CUENTA: REGISTRO, INICIO Y CIERRE DE SESIÓN
# ==========================================================

def login_vista(request):
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect("panel")
        return redirect("home")

    error = ""

    if request.method == "POST":
        correo = request.POST.get("correo", "").strip()
        clave = request.POST.get("clave", "")
        recordar = request.POST.get("recordar")

        usuario = authenticate(
            request,
            username=correo,
            password=clave
        )

                # Segundo intento con el usuario en minúsculas
        if usuario is None:
            usuario = authenticate(
                request,
                username=correo.lower(),
                password=clave
            )

        if usuario is not None:

            # Limpiar los datos del carrito de la sesión anterior
            request.session.pop("carrito", None)
            request.session.pop("cupon", None)
            request.session.pop("mensaje_cupon", None)

            # Iniciar sesión
            login(request, usuario)

            if recordar:
                request.session.set_expiry(1209600)
            else:
                request.session.set_expiry(0)

            # Redirigir según el tipo de usuario
            if usuario.is_superuser:
                return redirect("panel")

            return redirect("home")

        error = "Correo electrónico o contraseña incorrectos."

    return render(
        request,
        "principal/login.html",
        {"error": error}
    )

def registro(request):
    error = ""

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        nombre = request.POST.get("nombre", "").strip()
        apellidos = request.POST.get("apellidos", "").strip()
        correo = request.POST.get("correo", "").strip().lower()
        clave = request.POST.get("clave", "")
        clave2 = request.POST.get("clave2", "")
        terminos = request.POST.get("terminos")

        if not all([nombre, apellidos, correo, clave, clave2]):
            error = "Completa todos los campos."

        elif not terminos:
            error = "Debes aceptar los términos y el aviso de privacidad."

        elif clave != clave2:
            error = "Las contraseñas no coinciden."

        elif User.objects.filter(username__iexact=correo).exists():
            error = "Este correo electrónico ya está registrado."

        else:
            try:
                validate_password(clave)

                User.objects.create_user(
                    username=correo,
                    email=correo,
                    password=clave,
                    first_name=nombre,
                    last_name=apellidos
                )

                messages.success(
                    request,
                    "¡Tu cuenta se creó correctamente! Ya puedes iniciar sesión."
                )

                return redirect("login")

            except ValidationError as errores:
                error = " ".join(errores.messages)

    return render(
        request,
        "principal/registro.html",
        {"error": error}
    )


def cerrar_sesion(request):

    # Limpiar datos del carrito
    request.session.pop("carrito", None)
    request.session.pop("cupon", None)
    request.session.pop("mensaje_cupon", None)

    logout(request)

    return redirect("home")



# ==========================================================
# ADMINISTRACIÓN
# ==========================================================

@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url="home"
)
def panel(request):
    # Pedidos registrados en la base de datos
    pedidos_db = Pedido.objects.order_by("-fecha")

    # Pedidos recientes
    pedidos_recientes = [
        preparar_pedido(pedido)
        for pedido in pedidos_db[:4]
    ]

    # Ventas de pedidos entregados
    total_ventas = sum(
        (pedido.total for pedido in pedidos_db.filter(estado="entregado")),
        Decimal("0.00")
    )

    # Pedidos pendientes de preparar
    pedidos_pendientes = pedidos_db.filter(
        estado__in=["pendiente", "confirmado", "preparando"]
    ).count()

    # Clientes registrados mediante pedidos
    total_clientes = pedidos_db.values(
        "correo"
    ).distinct().count()

    # Productos activos
    productos_activos = Producto.objects.filter(
        activo=True
    ).count()

    # Métricas reales
    metricas = [
        {
            "titulo": "Ventas realizadas",
            "valor": f"${total_ventas:,.2f}",
            "nota": "Total de pedidos entregados",
        },
        {
            "titulo": "Pedidos nuevos",
            "valor": pedidos_db.count(),
            "nota": f"{pedidos_pendientes} pendientes de preparar",
        },
        {
            "titulo": "Clientes",
            "valor": total_clientes,
            "nota": "Clientes con pedidos registrados",
        },
        {
            "titulo": "Productos activos",
            "valor": productos_activos,
            "nota": "Productos activos en catálogo",
        },
    ]

    # Productos destacados
    productos_top = Producto.objects.filter(
        activo=True
    ).order_by("-id")[:3]

    contexto = {
        "metricas": metricas,
        "pedidos": pedidos_recientes,
        "productos_top": productos_top,
    }

    return render(request, "principal/admin.html", contexto)
# ==========================================================
# MENSAJES DE CONTACTO
# ==========================================================
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url="home"
)
def ver_mensajes(request):
    mensajes = MensajeContacto.objects.all()

    contexto = {
        "mensajes": mensajes,
        "total_mensajes": mensajes.count(),
    }

    return render(
        request,
        "principal/mensajes_contacto.html",
        contexto
    )


# ==========================================================
# GESTIÓN DE PRODUCTOS
# ==========================================================
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url="home"
)
def gestionar_productos(request):
    contexto = {
        "productos": Producto.objects.select_related(
            "categoria"
        ).all(),
    }

    return render(
        request,
        "principal/gestionar_productos.html",
        contexto,
    )



# ==========================================================
# GESTIÓN DE PEDIDOS
# ==========================================================
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url="home"
)
def pedidos(request):
    pedidos_db = Pedido.objects.order_by("-fecha")

    contexto = {
        "pedidos": [
            preparar_pedido(pedido)
            for pedido in pedidos_db
        ],
        "estados": Pedido.ESTADOS,
    }

    return render(
        request,
        "principal/pedidos.html",
        contexto
    )


# ==========================================================
# ACTUALIZAR ESTADO DEL PEDIDO
# ==========================================================
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url="home"
)
def actualizar_estado_pedido(request, pedido_id):
    if request.method == "POST":
        pedido = get_object_or_404(
            Pedido,
            id=pedido_id
        )

        nuevo_estado = request.POST.get("estado", "")

        estados_validos = dict(Pedido.ESTADOS)

        if nuevo_estado in estados_validos:
            pedido.estado = nuevo_estado
            pedido.save(update_fields=["estado"])

    return redirect("pedidos")


# ==========================================================
# GESTIÓN DE CLIENTES
# ==========================================================
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url="home"
)
def clientes(request):
    clientes_db = Pedido.objects.values(
        "nombre_cliente",
        "correo",
        "ciudad"
    ).annotate(
        pedidos=Count("id")
    ).order_by("nombre_cliente")

    lista_clientes = []

    for cliente in clientes_db:
        lista_clientes.append({
            "nombre": cliente["nombre_cliente"],
            "correo": cliente["correo"],
            "ciudad": cliente["ciudad"],
            "pedidos": cliente["pedidos"],
            "inicial": cliente["nombre_cliente"][:1].upper(),
        })

    contexto = {
        "clientes": lista_clientes,
    }

    return render(
        request,
        "principal/clientes.html",
        contexto
    )


# ==========================================================
# PROVEEDORES
# ==========================================================
@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url="home"
)
def proveedores(request):
    contexto = {
        "proveedores": PROVEEDORES,
        "total_proveedores": len(PROVEEDORES),
        "proveedores_activos": sum(
            1 for proveedor in PROVEEDORES
            if proveedor["estado"] == "Activo"
        ),
        "proveedores_inactivos": sum(
            1 for proveedor in PROVEEDORES
            if proveedor["estado"] == "Inactivo"
        ),
    }

    return render(
        request,
        "principal/proveedores.html",
        contexto,
    )


# ==========================================================
# AGREGAR PRODUCTO AL CARRITO
# ==========================================================

def agregar_carrito(request, producto_id):
    if request.method != "POST":
        return redirect("productos")

    producto = get_object_or_404(
        Producto,
        id=producto_id,
        activo=True
    )

    talla = request.POST.get("talla", "").strip()
    cantidad = request.POST.get("cantidad", "1")

    # VALIDAR TALLA
    if not talla or talla not in producto.tallas:
        return redirect(
            "detalle",
            producto_id=producto_id
        )

    # VALIDAR CANTIDAD
    try:
        cantidad = int(cantidad)

        if cantidad < 1 or cantidad > 20:
            cantidad = 1

    except (ValueError, TypeError):
        cantidad = 1

    carrito = request.session.get("carrito", [])
    encontrado = False

    for item in carrito:
        if (
            str(item.get("producto_id", item.get("id")))
            == str(producto.id)
            and item.get("talla") == talla
        ):
            item["producto_id"] = producto.id
            item["cantidad"] = (
                int(item.get("cantidad", 0)) + cantidad
            )
            encontrado = True
            break

    if not encontrado:
        carrito.append({
            "producto_id": producto.id,
            "talla": talla,
            "cantidad": cantidad,
        })

    request.session["carrito"] = carrito
    request.session.modified = True

    return redirect("carrito")
