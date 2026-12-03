from django.contrib import admin
from django.contrib import messages

from .models import Perfil
from lugares.models import Lugar


def sincronizar_lugar_organizacion(
    perfil
):

    if (
        perfil.tipo_usuario
        != Perfil.NEGOCIO
    ):
        return


    nombre = (
        perfil.nombre_negocio
        or
        perfil.usuario.first_name
        or
        perfil.usuario.username
    )

    descripcion = (
        perfil.descripcion_negocio
        or
        'Organización registrada en Planify.'
    )

    categoria = (
        perfil.categoria_negocio
        or
        'Organización local'
    )


    lugar = perfil.lugar_negocio


    if not lugar:

        lugar = Lugar.objects.create(
            nombre=nombre,
            descripcion=descripcion,
            direccion=
                perfil.direccion_negocio
                or
                'Dirección pendiente',
            comuna=
                perfil.comuna
                or
                'Sin comuna',
            categoria=categoria,
            activo=
                perfil.estado_negocio
                == 'VERIFICADO'
        )

        perfil.lugar_negocio = lugar
        perfil.save(
            update_fields=[
                'lugar_negocio'
            ]
        )

        return


    lugar.nombre = nombre
    lugar.descripcion = descripcion
    lugar.direccion = (
        perfil.direccion_negocio
        or
        lugar.direccion
        or
        'Dirección pendiente'
    )
    lugar.comuna = (
        perfil.comuna
        or
        lugar.comuna
        or
        'Sin comuna'
    )
    lugar.categoria = categoria
    lugar.activo = (
        perfil.estado_negocio
        == 'VERIFICADO'
    )
    lugar.save()


@admin.register(Perfil)
class PerfilAdmin(
    admin.ModelAdmin
):

    list_display = (
        'usuario',
        'tipo_usuario',
        'nombre_negocio',
        'rut_negocio',
        'estado_negocio',
        'comuna',
        'fecha_creacion',
    )


    list_filter = (
        'tipo_usuario',
        'estado_negocio',
        'comuna',
    )


    search_fields = (
        'usuario__username',
        'usuario__email',
        'usuario__first_name',
        'nombre_negocio',
        'rut_negocio',
        'direccion_negocio',
    )


    list_editable = (
        'estado_negocio',
    )


    actions = (
        'marcar_como_verificado',
        'marcar_como_pendiente',
        'marcar_como_rechazado',
    )


    fieldsets = (
        (
            'Cuenta',
            {
                'fields': (
                    'usuario',
                    'tipo_usuario',
                )
            }
        ),
        (
            'Datos de la persona',
            {
                'fields': (
                    'rango_edad',
                    'comuna',
                    'intereses',
                )
            }
        ),
        (
            'Datos de la organización',
            {
                'fields': (
                    'nombre_negocio',
                    'rut_negocio',
                    'direccion_negocio',
                    'descripcion_negocio',
                    'categoria_negocio',
                    'lugar_negocio',
                    'estado_negocio',
                )
            }
        ),
    )


    @admin.action(
        description=
            '✅ Verificar organizaciones seleccionadas'
    )
    def marcar_como_verificado(
        self,
        request,
        queryset
    ):

        organizaciones = (
            queryset
            .filter(
                tipo_usuario=
                    Perfil.NEGOCIO
            )
        )

        cantidad = 0


        for perfil in organizaciones:

            perfil.estado_negocio = (
                'VERIFICADO'
            )
            perfil.save(
                update_fields=[
                    'estado_negocio'
                ]
            )

            sincronizar_lugar_organizacion(
                perfil
            )

            cantidad += 1


        self.message_user(
            request,
            (
                f'{cantidad} organización(es) '
                'marcada(s) como VERIFICADA(S).'
            ),
            level=messages.SUCCESS
        )


    @admin.action(
        description=
            '⏳ Marcar organizaciones como pendientes'
    )
    def marcar_como_pendiente(
        self,
        request,
        queryset
    ):

        organizaciones = (
            queryset
            .filter(
                tipo_usuario=
                    Perfil.NEGOCIO
            )
        )

        cantidad = 0


        for perfil in organizaciones:

            perfil.estado_negocio = (
                'PENDIENTE'
            )
            perfil.save(
                update_fields=[
                    'estado_negocio'
                ]
            )

            sincronizar_lugar_organizacion(
                perfil
            )

            cantidad += 1


        self.message_user(
            request,
            (
                f'{cantidad} organización(es) '
                'marcada(s) como PENDIENTE(S).'
            ),
            level=messages.WARNING
        )


    @admin.action(
        description=
            '❌ Rechazar organizaciones seleccionadas'
    )
    def marcar_como_rechazado(
        self,
        request,
        queryset
    ):

        organizaciones = (
            queryset
            .filter(
                tipo_usuario=
                    Perfil.NEGOCIO
            )
        )

        cantidad = 0


        for perfil in organizaciones:

            perfil.estado_negocio = (
                'RECHAZADO'
            )
            perfil.save(
                update_fields=[
                    'estado_negocio'
                ]
            )

            sincronizar_lugar_organizacion(
                perfil
            )

            cantidad += 1


        self.message_user(
            request,
            (
                f'{cantidad} organización(es) '
                'marcada(s) como RECHAZADA(S).'
            ),
            level=messages.ERROR
        )


    def save_model(
        self,
        request,
        obj,
        form,
        change
    ):

        super().save_model(
            request,
            obj,
            form,
            change
        )


        if (
            obj.tipo_usuario
            == Perfil.NEGOCIO
        ):

            user = obj.usuario

            cambios_usuario = False


            if user.is_staff:

                user.is_staff = False
                cambios_usuario = True


            if user.is_superuser:

                user.is_superuser = False
                cambios_usuario = True


            if cambios_usuario:

                user.save(
                    update_fields=[
                        'is_staff',
                        'is_superuser',
                    ]
                )


            sincronizar_lugar_organizacion(
                obj
            )
