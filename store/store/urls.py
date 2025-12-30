from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    path('', include('courses.urls')),  
  
]

if settings.DEBUG: #If the project was in local mode
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
