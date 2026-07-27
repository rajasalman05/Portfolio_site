from django.contrib.sitemaps import Sitemap
from django.urls import reverse

class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        # Aapke urls.py mein jo routes ke names hain: 'index' aur 'blog_list'
        return ['index', 'blog_list']

    def location(self, item):
        return reverse(item)