from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from institucional import views
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # --- AUTENTICACIÓN ---
    path('accounts/login/', auth_views.LoginView.as_view(template_name='institucional/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # --- EL TRAMPOLÍN (Redirección por defecto de Django) ---
    path('accounts/profile/', RedirectView.as_view(url='/', permanent=False)),

    # --- PANELES PRINCIPALES ---
    path('', views.home, name='home'), 
    path('alumno/', views.panel_alumno, name='panel_alumno'),
    path('maestro/', views.panel_maestro, name='panel_maestro'),
    
    # --- MURO DE AVISOS ---
    path('avisos/', views.muro_avisos, name='muro_avisos'),

    # --- SEGURIDAD: CAMBIO DE CONTRASEÑA ---
    # Importante: El 'name' debe ser exactamente 'password_change' para que Django lo reconozca internamente
    path('cambiar-password/', auth_views.PasswordChangeView.as_view(
        template_name='institucional/cambiar_password.html',
        success_url='/cambiar-password/exito/'
    ), name='cambiar_password'),

    # El 'name' debe ser exactamente 'password_change_done' para que el proceso termine bien
    path('cambiar-password/exito/', auth_views.PasswordChangeDoneView.as_view(
        template_name='institucional/password_exito.html'
    ), name='password_change_done'),
]