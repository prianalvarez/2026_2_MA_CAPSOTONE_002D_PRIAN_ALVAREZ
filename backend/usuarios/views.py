from django.contrib.auth import authenticate
from django.contrib.auth.models import User

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated
)

from rest_framework.authtoken.models import Token

from .serializers import RegistroSerializer
from .models import Perfil
from lugares.models import Lugar


# =====================================================
# DATOS DEL USUARIO AUTENTICADO
# =====================================================

def datos_usuario(user):

    if user.is_superuser:

        return {
            'id': user.id,
            'nombre': user.first_name,
            'email': user.email,
            'tipo_usuario': 'ADMIN',
            'estado_negocio': None,
            'nombre_negocio': None,
            'rut_negocio': None,
            'direccion_negocio': None,
            'descripcion_negocio': None,
            'categoria_negocio': None,
            'lugar_negocio_id': None,
            'comuna': None,
        }


    perfil = getattr(
        user,
        'perfil',
        None
    )


    return {
        'id': user.id,
        'nombre': user.first_name,
        'email': user.email,

        'tipo_usuario':
            perfil.tipo_usuario
            if perfil
            else 'PERSONA',

        'estado_negocio':
            perfil.estado_negocio
            if perfil
            else None,

        'nombre_negocio':
            perfil.nombre_negocio
            if perfil
            else None,

        'rut_negocio':
            perfil.rut_negocio
            if perfil
            else None,

        'direccion_negocio':
            perfil.direccion_negocio
            if perfil
            else None,

        'descripcion_negocio':
            perfil.descripcion_negocio
            if perfil
            else None,

        'categoria_negocio':
            perfil.categoria_negocio
            if perfil
            else None,

        'lugar_negocio_id':
            perfil.lugar_negocio_id
            if perfil
            else None,

        'comuna':
            perfil.comuna
            if perfil
            else None,
    }


# =====================================================
# REGISTRO
# =====================================================

class RegistroView(APIView):

    permission_classes = [
        AllowAny
    ]


    def post(
        self,
        request
    ):

        serializer = RegistroSerializer(
            data=request.data
        )


        if serializer.is_valid():

            user = serializer.save()

            token, _ = (
                Token.objects.get_or_create(
                    user=user
                )
            )


            return Response(
                {
                    'mensaje':
                        'Usuario registrado correctamente.',

                    'token':
                        token.key,

                    'usuario':
                        datos_usuario(user)
                },
                status=
                    status.HTTP_201_CREATED
            )


        return Response(
            serializer.errors,
            status=
                status.HTTP_400_BAD_REQUEST
        )


# =====================================================
# LOGIN
# =====================================================

class LoginView(APIView):

    permission_classes = [
        AllowAny
    ]


    def post(
        self,
        request
    ):

        identificador = (
            request.data
            .get(
                'email',
                ''
            )
            .strip()
        )


        password = (
            request.data.get(
                'password',
                ''
            )
        )


        usuario_encontrado = None


        if '@' in identificador:

            usuario_encontrado = (
                User.objects
                .filter(
                    email__iexact=
                        identificador
                )
                .first()
            )


        if not usuario_encontrado:

            usuario_encontrado = (
                User.objects
                .filter(
                    username__iexact=
                        identificador
                )
                .first()
            )


        user = None


        if usuario_encontrado:

            user = authenticate(
                username=
                    usuario_encontrado.username,
                password=password
            )


        if not user:

            return Response(
                {
                    'error':
                        'Correo o contraseña incorrectos.'
                },
                status=
                    status.HTTP_400_BAD_REQUEST
            )


        token, _ = (
            Token.objects.get_or_create(
                user=user
            )
        )


        return Response({
            'token':
                token.key,

            'usuario':
                datos_usuario(user)
        })


# =====================================================
# USUARIO ACTUAL
# =====================================================

class UsuarioActualView(APIView):

    permission_classes = [
        IsAuthenticated
    ]


    def get(
        self,
        request
    ):

        return Response(
            datos_usuario(
                request.user
            )
        )


# =====================================================
# LOGOUT
# =====================================================

class LogoutView(APIView):

    permission_classes = [
        IsAuthenticated
    ]


    def post(
        self,
        request
    ):

        if request.auth:
            request.auth.delete()


        return Response({
            'mensaje':
                'Sesión cerrada correctamente.'
        })



# =====================================================
# UBICACIÓN / PERFIL DE ORGANIZACIÓN
# =====================================================

class OrganizacionUbicacionView(APIView):

    permission_classes = [
        IsAuthenticated
    ]


    def _perfil_negocio(
        self,
        request
    ):

        perfil = getattr(
            request.user,
            'perfil',
            None
        )


        if (
            not perfil
            or perfil.tipo_usuario
            != Perfil.NEGOCIO
        ):

            return None


        return perfil


    def get(
        self,
        request
    ):

        perfil = self._perfil_negocio(
            request
        )


        if not perfil:

            return Response(
                {
                    'error':
                        'Esta cuenta no corresponde a una organización.'
                },
                status=
                    status.HTTP_403_FORBIDDEN
            )


        return Response(
            datos_usuario(
                request.user
            )
        )


    def put(
        self,
        request
    ):

        perfil = self._perfil_negocio(
            request
        )


        if not perfil:

            return Response(
                {
                    'error':
                        'Esta cuenta no corresponde a una organización.'
                },
                status=
                    status.HTTP_403_FORBIDDEN
            )


        nombre = (
            request.data
            .get(
                'nombre_negocio',
                perfil.nombre_negocio
            )
            .strip()
        )

        direccion = (
            request.data
            .get(
                'direccion_negocio',
                perfil.direccion_negocio
            )
            .strip()
        )

        comuna = (
            request.data
            .get(
                'comuna',
                perfil.comuna
            )
            .strip()
        )

        descripcion = (
            request.data
            .get(
                'descripcion_negocio',
                perfil.descripcion_negocio
            )
            .strip()
        )

        categoria = (
            request.data
            .get(
                'categoria_negocio',
                perfil.categoria_negocio
            )
            .strip()
            or
            'Organización local'
        )


        if not nombre:

            return Response(
                {
                    'error':
                        'Debes indicar el nombre de la organización.'
                },
                status=
                    status.HTTP_400_BAD_REQUEST
            )


        if not direccion:

            return Response(
                {
                    'error':
                        'Debes indicar la dirección de la organización.'
                },
                status=
                    status.HTTP_400_BAD_REQUEST
            )


        if not comuna:

            return Response(
                {
                    'error':
                        'Debes indicar la comuna de la organización.'
                },
                status=
                    status.HTTP_400_BAD_REQUEST
            )


        perfil.nombre_negocio = nombre
        perfil.direccion_negocio = direccion
        perfil.comuna = comuna
        perfil.descripcion_negocio = descripcion
        perfil.categoria_negocio = categoria


        lugar = perfil.lugar_negocio


        if not lugar:

            lugar = Lugar.objects.create(
                nombre=nombre,
                descripcion=
                    descripcion
                    or
                    'Organización registrada en Planify.',
                direccion=direccion,
                comuna=comuna,
                categoria=categoria,
                activo=
                    perfil.estado_negocio
                    == 'VERIFICADO'
            )

            perfil.lugar_negocio = lugar

        else:

            lugar.nombre = nombre
            lugar.descripcion = (
                descripcion
                or
                'Organización registrada en Planify.'
            )
            lugar.direccion = direccion
            lugar.comuna = comuna
            lugar.categoria = categoria
            lugar.activo = (
                perfil.estado_negocio
                == 'VERIFICADO'
            )
            lugar.save()


        perfil.save()


        return Response({
            'mensaje':
                'Ubicación de la organización actualizada correctamente.',
            'usuario':
                datos_usuario(
                    request.user
                )
        })



# =====================================================
# ORGANIZACIONES PÚBLICAS VERIFICADAS
# =====================================================

class OrganizacionesPublicasView(APIView):

    permission_classes = [
        AllowAny
    ]


    def get(
        self,
        request
    ):

        perfiles = (
            Perfil.objects
            .select_related(
                'usuario',
                'lugar_negocio'
            )
            .filter(
                tipo_usuario=
                    Perfil.NEGOCIO,
                estado_negocio=
                    'VERIFICADO',
                lugar_negocio__isnull=False,
                lugar_negocio__activo=True
            )
            .order_by(
                '-fecha_creacion'
            )
        )


        organizaciones = []


        for perfil in perfiles:

            lugar = (
                perfil.lugar_negocio
            )

            organizaciones.append({
                'id':
                    perfil.id,

                'nombre':
                    perfil.nombre_negocio,

                'responsable':
                    perfil.usuario.first_name,

                'comuna':
                    perfil.comuna,

                'direccion':
                    perfil.direccion_negocio,

                'categoria':
                    perfil.categoria_negocio
                    or
                    'Organización local',

                'descripcion':
                    perfil.descripcion_negocio
                    or
                    'Organización registrada en Planify.',

                'lugar_id':
                    lugar.id,

                'fecha_creacion':
                    perfil.fecha_creacion,
            })


        return Response(
            organizaciones
        )
