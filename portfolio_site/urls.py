from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.views.generic import RedirectView

# Aapki file ka naam sitemap.py hai, isliye .sitemap se import kar rahe hain
from .sitemap import StaticViewSitemap, ProjectSitemap, PostSitemap

sitemaps = {
    'static': StaticViewSitemap,
    'projects': ProjectSitemap,
    'posts': PostSitemap,
}

urlpatterns = [
    # Django admin logs in through the dashboard login, which limits wrong-password tries.
    path('admin/login/', RedirectView.as_view(pattern_name='dashboard:login', query_string=True)),
    path('admin/', admin.site.urls),
    path('dashboard/', include('core.dashboard_urls')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])