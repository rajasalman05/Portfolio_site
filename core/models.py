from django.db import models


class Profile(models.Model):
    """Singleton-style model — one row holds the site owner's identity."""
    full_name = models.CharField(max_length=120)
    role_title = models.CharField(max_length=150, help_text="e.g. Full-Stack Developer")
    tagline = models.CharField(max_length=200, blank=True, help_text="Short one-liner under the title")
    bio = models.TextField()
    email = models.EmailField()
    location = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to='profile/', blank=True, null=True)
    resume = models.FileField(upload_to='resume/', blank=True, null=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    years_experience = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profile"


class SkillCategory(models.TextChoices):
    LANGUAGE = 'language', 'Language'
    FRONTEND = 'frontend', 'Frontend'
    BACKEND = 'backend', 'Backend'
    DATABASE = 'database', 'Database'
    TOOLS = 'tools', 'Tools & DevOps'
    PROFESSIONAL = 'professional', 'Professional Skill'


class Skill(models.Model):
    name = models.CharField(max_length=60)
    category = models.CharField(max_length=20, choices=SkillCategory.choices, default=SkillCategory.LANGUAGE)
    proficiency = models.PositiveSmallIntegerField(default=80, help_text="0-100, used for the skill bar width")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['category', 'order', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class Project(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=200)
    description = models.TextField()
    tech_stack = models.CharField(max_length=250, help_text="Comma separated, e.g. Django, React, PostgreSQL")
    image = models.ImageField(upload_to='projects/', blank=True, null=True)
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    featured = models.BooleanField(default=False, help_text="Show prominently at the top")
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-featured', 'order', '-created_at']

    def __str__(self):
        return self.title

    def tech_list(self):
        return [t.strip() for t in self.tech_stack.split(',') if t.strip()]

    DEMO_IMAGE_COUNT = 6

    # Projects that have their own preview artwork in static/images/projects/.
    OWN_IMAGES = {
        'karobar-ai': 'karobar-ai.svg',
        'rsn-id-studio': 'rsn-id-studio.svg',
        'rsn-portfolio': 'rsn-portfolio.svg',
        'hr-management-system': 'hr-management-system.webp',
        'ayan-portfolio': 'ayan-portfolio.webp',
        'waterlink-delivery-app': 'waterlink-delivery-app.webp',
        'raja-store-ecommerce': 'raja-store-ecommerce.webp',
        'rahnuma-ai-education': 'rahnuma-ai-education.webp',
    }

    def demo_image(self):
        """Static image shown until a real image is uploaded."""
        if self.slug in self.OWN_IMAGES:
            return f"images/projects/{self.OWN_IMAGES[self.slug]}"
        return f"images/projects/demo-{(self.pk or 0) % self.DEMO_IMAGE_COUNT + 1}.svg"


class Experience(models.Model):
    role = models.CharField(max_length=120)
    company = models.CharField(max_length=120)
    location = models.CharField(max_length=120, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True, help_text="Leave blank if currently working here")
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', '-start_date']

    def __str__(self):
        return f"{self.role} @ {self.company}"

    def is_current(self):
        return self.end_date is None


class Education(models.Model):
    degree = models.CharField(max_length=150, help_text="e.g. B.Sc in Computer Science")
    institution = models.CharField(max_length=150)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True, help_text="Leave blank if ongoing")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', '-start_date']
        verbose_name_plural = "Education"

    def __str__(self):
        return f"{self.degree} — {self.institution}"

    def is_current(self):
        return self.end_date is None


class Certification(models.Model):
    KIND_CHOICES = [('certification', 'Certification / course'), ('achievement', 'Achievement / hackathon')]

    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default='certification')
    title = models.CharField(max_length=120)
    issuer = models.CharField(max_length=150, blank=True, help_text="Institute or organiser, e.g. Professional IT Institute")
    detail = models.CharField(max_length=200, blank=True, help_text="One short line, e.g. Diploma in Information Technology")
    status = models.CharField(max_length=40, blank=True, help_text="e.g. In progress, 2026")
    period = models.CharField(max_length=60, blank=True, help_text="e.g. Aug 2025 – Oct 2025, or 30 Nov 2026")
    highlight = models.CharField(max_length=60, blank=True, help_text="Short badge, e.g. Grade A+ or 12-hour hackathon")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    excerpt = models.CharField(max_length=250, help_text="Short summary shown on the blog list page")
    content = models.TextField(help_text="Supports plain text / basic HTML")
    cover_image = models.ImageField(upload_to='blog/', blank=True, null=True)
    is_published = models.BooleanField(default=True)
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-published_at']

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject or 'No subject'}"


class PageView(models.Model):
    """One public page visit. No raw IP is stored: visitors are a daily anonymous hash."""
    path = models.CharField(max_length=300)
    referrer = models.CharField(max_length=200, blank=True, help_text="Referring website (domain only)")
    device = models.CharField(max_length=10, default='desktop')
    visitor = models.CharField(max_length=32, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.path} @ {self.created_at:%Y-%m-%d %H:%M}"
