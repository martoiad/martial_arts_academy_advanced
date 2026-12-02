from django.contrib import admin
from django.urls import include, path
from martial_arts_academy.views import HomeView

from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('admin/', admin.site.urls),
    path('martial-arts/', include('martial_arts.urls')),
    path('events/', include('events.urls')),
    path('curriculum/', include('curriculum.urls')),
    path('accounts/', include('accounts.urls')),
    path('training/', include('training.urls')),
    path('api/training/', include('training.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
