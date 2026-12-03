from django.urls import path

from .views import (
    RegistroView,
    LoginView,
    LogoutView,
    UsuarioActualView,
    OrganizacionUbicacionView,
    OrganizacionesPublicasView
)


urlpatterns = [

    path(
        'register/',
        RegistroView.as_view(),
        name='register'
    ),

    path(
        'login/',
        LoginView.as_view(),
        name='login'
    ),

    path(
        'me/',
        UsuarioActualView.as_view(),
        name='me'
    ),

    path(
        'logout/',
        LogoutView.as_view(),
        name='logout'
    ),

    path(
        'organizacion/ubicacion/',
        OrganizacionUbicacionView.as_view(),
        name='organizacion-ubicacion'
    ),

    path(
        'organizaciones/',
        OrganizacionesPublicasView.as_view(),
        name='organizaciones-publicas'
    ),
]