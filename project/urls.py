from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from hirebridge.report_views import admin_report   

urlpatterns = [
    path('admin/', admin.site.urls),
    path('report/', admin_report, name='admin_report'),   
    path('', include('hirebridge.urls')),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)