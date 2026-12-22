from .models import Post, Project


def command_palette(request):
    """Projects and posts for the Ctrl+K search palette, available on every page."""
    if request.path.startswith(('/admin', '/dashboard')):
        return {}
    try:
        return {
            'palette_projects': list(Project.objects.only('title', 'slug', 'short_description')[:20]),
            'palette_posts': list(Post.objects.filter(is_published=True).only('title', 'slug')[:20]),
        }
    except Exception:
        # Never break page rendering because of the palette (e.g. before migrations run)
        return {'palette_projects': [], 'palette_posts': []}
