from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from core.models import Post, Project


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        return ['index', 'blog_list']

    def location(self, item):
        return reverse(item)


class ProjectSitemap(Sitemap):
    priority = 0.7
    changefreq = 'monthly'

    def items(self):
        return Project.objects.all()

    def location(self, obj):
        return reverse('project_detail', args=[obj.slug])


class PostSitemap(Sitemap):
    priority = 0.6
    changefreq = 'monthly'

    def items(self):
        return Post.objects.filter(is_published=True)

    def location(self, obj):
        return reverse('blog_detail', args=[obj.slug])

    def lastmod(self, obj):
        return obj.published_at
