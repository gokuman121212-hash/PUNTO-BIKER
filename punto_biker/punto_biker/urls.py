from django.contrib import admin
from django.urls import path
from tienda.views import index, api_sesion, api_registro, api_login, api_logout

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/sesion/', api_sesion, name='api_sesion'),
    path('api/auth/registro/', api_registro, name='api_registro'),
    path('api/auth/login/', api_login, name='api_login'),
    path('api/auth/logout/', api_logout, name='api_logout'),
    path('', index, name='index'),
]
