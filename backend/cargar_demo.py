import os
import django

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings'
)

django.setup()

from django.contrib.auth.models import User

from lugares.models import Lugar
from usuarios.models import Perfil


DEMO_PASSWORD = os.getenv(
    'PLANIFY_DEMO_PASSWORD',
    ''
).strip()


if not DEMO_PASSWORD:

    print(
        'PLANIFY_DEMO_PASSWORD no está definido. '
        'Se omite la creación de cuentas demo.'
    )

    raise SystemExit(0)


def crear_usuario_persona():

    email = (
        'usuario.demo@planify.cl'
    )

    user, _ = (
        User.objects.get_or_create(
            username=email,
            defaults={
                'email': email,
                'first_name':
                    'Usuario Demo'
            }
        )
    )

    user.email = email
    user.first_name = (
        'Usuario Demo'
    )
    user.is_active = True
    user.is_staff = False
    user.is_superuser = False
    user.set_password(
        DEMO_PASSWORD
    )
    user.save()


    Perfil.objects.update_or_create(
        usuario=user,
        defaults={
            'tipo_usuario':
                Perfil.PERSONA,
            'rango_edad':
                '25-34',
            'comuna':
                'Maipú',
            'intereses':
                'Cultura, gastronomía, parques',
            'nombre_negocio':
                '',
            'rut_negocio':
                None,
            'direccion_negocio':
                '',
            'descripcion_negocio':
                '',
            'categoria_negocio':
                'Organización local',
            'lugar_negocio':
                None,
            'estado_negocio':
                'NO_APLICA',
        }
    )


    print(
        'Usuario demo listo: '
        + email
    )


def crear_organizacion(
    email,
    responsable,
    nombre,
    rut,
    direccion,
    comuna,
    categoria,
    descripcion,
    estado
):

    user, _ = (
        User.objects.get_or_create(
            username=email,
            defaults={
                'email': email,
                'first_name':
                    responsable
            }
        )
    )

    user.email = email
    user.first_name = responsable
    user.is_active = True
    user.is_staff = False
    user.is_superuser = False
    user.set_password(
        DEMO_PASSWORD
    )
    user.save()


    Perfil.objects.exclude(
        usuario=user
    ).filter(
        rut_negocio=rut
    ).update(
        rut_negocio=None
    )


    perfil, _ = (
        Perfil.objects
        .get_or_create(
            usuario=user,
            defaults={
                'tipo_usuario':
                    Perfil.NEGOCIO
            }
        )
    )


    lugar = (
        perfil.lugar_negocio
    )


    if not lugar:

        lugar = Lugar.objects.create(
            nombre=nombre,
            descripcion=descripcion,
            direccion=direccion,
            comuna=comuna,
            categoria=categoria,
            activo=(
                estado
                == 'VERIFICADO'
            )
        )

    else:

        lugar.nombre = nombre
        lugar.descripcion = (
            descripcion
        )
        lugar.direccion = (
            direccion
        )
        lugar.comuna = comuna
        lugar.categoria = (
            categoria
        )
        lugar.activo = (
            estado
            == 'VERIFICADO'
        )
        lugar.save()


    perfil.tipo_usuario = (
        Perfil.NEGOCIO
    )
    perfil.rango_edad = ''
    perfil.comuna = comuna
    perfil.intereses = ''
    perfil.nombre_negocio = nombre
    perfil.rut_negocio = rut
    perfil.direccion_negocio = (
        direccion
    )
    perfil.descripcion_negocio = (
        descripcion
    )
    perfil.categoria_negocio = (
        categoria
    )
    perfil.lugar_negocio = lugar
    perfil.estado_negocio = (
        estado
    )
    perfil.save()


    print(
        (
            'Organización demo lista: '
            f'{email} [{estado}]'
        )
    )


crear_usuario_persona()


crear_organizacion(
    email=
        'organizacion.demo@planify.cl',
    responsable=
        'Camila Demo',
    nombre=
        'Café Planify Demo',
    rut=
        '76123456-0',
    direccion=
        'Av. Providencia 1234',
    comuna=
        'Providencia',
    categoria=
        'Cafetería',
    descripcion=
        (
            'Cafetería de demostración '
            'para la presentación de Planify.'
        ),
    estado=
        'VERIFICADO'
)


crear_organizacion(
    email=
        'organizacion.pendiente@planify.cl',
    responsable=
        'Diego Demo',
    nombre=
        'Espacio Cultural Demo',
    rut=
        '77234567-4',
    direccion=
        'Av. Italia 1450',
    comuna=
        'Ñuñoa',
    categoria=
        'Centro cultural',
    descripcion=
        (
            'Organización de demostración '
            'pendiente de verificación.'
        ),
    estado=
        'PENDIENTE'
)


print(
    'CUENTAS DEMO PLANIFY COMPLETADAS'
)
