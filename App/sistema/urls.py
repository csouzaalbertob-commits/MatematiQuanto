from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings
from autentica.views import CustomLoginView, CustomLogoutView
from base import views as base_views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/login/', CustomLoginView.as_view(), name='login'),
    path('accounts/logout/', CustomLogoutView.as_view(), name='logout'),
    path('', base_views.landing, name='landing'),
    path('autentica/', include('autentica.urls', namespace='autentica')),
    path('dashboard/', base_views.dashboard, name='dashboard'),
    path('desempenho/', include('desempenho.urls', namespace='desempenho')),
    path('modulos/', include('modulos.urls', namespace='modulos')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

