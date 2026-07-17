from datetime import date
from django.core.management.base import BaseCommand
from core.models import Profile, Skill, Project, Experience, Education, Post, SkillCategory


class Command(BaseCommand):
    help = "Seed the database with sample portfolio data so the site is not empty on first run."

    def handle(self, *args, **options):
        if not Profile.objects.exists():
            Profile.objects.create(
                full_name="Raja Salman Nadeem",
                role_title="Front-End Developer",
                tagline="I build fast, reliable web applications end to end.",
                bio=(
                    "I'm a dedicated, self-assured and eager learner who is constantly looking for "
                    "opportunities to pick up new skills. I particularly enjoy putting my knowledge "
                    "into practice through web development, and I'm always looking to take on new, "
                    "challenging projects."
                ),
                email="raja.salman@example.com",
                location="Pakistan",
                github_url="https://github.com/",
                linkedin_url="https://linkedin.com/",
                twitter_url="https://twitter.com/",
                years_experience=2,
            )
            self.stdout.write(self.style.SUCCESS("Created sample profile"))

        if not Skill.objects.exists():
            sample_skills = [
                ("Python", SkillCategory.LANGUAGE, 90),
                ("JavaScript", SkillCategory.LANGUAGE, 85),
                ("HTML5 / CSS3", SkillCategory.FRONTEND, 92),
                ("React", SkillCategory.FRONTEND, 80),
                ("Django", SkillCategory.BACKEND, 88),
                ("REST APIs", SkillCategory.BACKEND, 85),
                ("PostgreSQL", SkillCategory.DATABASE, 78),
                ("Git & GitHub", SkillCategory.TOOLS, 90),
                ("Docker", SkillCategory.TOOLS, 70),
                ("Web Design", SkillCategory.PROFESSIONAL, 90),
                ("Team Collaboration", SkillCategory.PROFESSIONAL, 88),
                ("Problem Solving", SkillCategory.PROFESSIONAL, 92),
                ("Technical Writing", SkillCategory.PROFESSIONAL, 75),
            ]
            for i, (name, cat, prof) in enumerate(sample_skills):
                Skill.objects.create(name=name, category=cat, proficiency=prof, order=i)
            self.stdout.write(self.style.SUCCESS("Created sample skills"))

        if not Project.objects.exists():
            Project.objects.create(
                title="E-Commerce Platform",
                slug="ecommerce-platform",
                short_description="A full-featured online store with cart, checkout and admin dashboard.",
                description=(
                    "Built with Django and PostgreSQL on the backend and a React storefront on the "
                    "front-end. Includes product search, order tracking and a custom admin dashboard."
                ),
                tech_stack="Django, React, PostgreSQL, Stripe",
                github_url="https://github.com/",
                live_url="https://example.com/",
                featured=True,
                order=0,
            )
            Project.objects.create(
                title="Task Manager App",
                slug="task-manager-app",
                short_description="A collaborative task board with real-time updates.",
                description=(
                    "A Trello-style task manager with drag-and-drop boards, team workspaces and "
                    "real-time sync using WebSockets."
                ),
                tech_stack="Django, Channels, JavaScript",
                github_url="https://github.com/",
                live_url="",
                featured=True,
                order=1,
            )
            Project.objects.create(
                title="Weather Dashboard",
                slug="weather-dashboard",
                short_description="A clean weather dashboard powered by a public API.",
                description="Fetches live weather data and displays forecasts with interactive charts.",
                tech_stack="JavaScript, Chart.js, REST API",
                github_url="https://github.com/",
                live_url="https://example.com/",
                featured=False,
                order=2,
            )
            self.stdout.write(self.style.SUCCESS("Created sample projects"))

        if not Experience.objects.exists():
            Experience.objects.create(
                role="Backend Developer",
                company="Tech Solutions Pvt Ltd",
                location="Bengaluru, India",
                start_date=date(2023, 6, 1),
                end_date=None,
                description="Building and maintaining Django REST APIs serving 50k+ daily users.",
                order=0,
            )
            Experience.objects.create(
                role="Junior Web Developer",
                company="StartUp Studio",
                location="Remote",
                start_date=date(2021, 7, 1),
                end_date=date(2023, 5, 31),
                description="Developed responsive websites and internal tools for early-stage startups.",
                order=1,
            )
            self.stdout.write(self.style.SUCCESS("Created sample experience"))

        if not Education.objects.exists():
            Education.objects.create(
                degree="B.Tech in Computer Science",
                institution="National Institute of Technology",
                start_date=date(2019, 7, 1),
                end_date=date(2023, 5, 31),
                description="Focused on web technologies, databases and software engineering.",
                order=0,
            )
            Education.objects.create(
                degree="Higher Secondary (Science)",
                institution="City Public School",
                start_date=date(2017, 6, 1),
                end_date=date(2019, 4, 30),
                description="",
                order=1,
            )
            self.stdout.write(self.style.SUCCESS("Created sample education"))

        if not Post.objects.exists():
            Post.objects.create(
                title="Why I Switched to Django for Backend Projects",
                slug="why-i-switched-to-django",
                excerpt="A few reasons Django's batteries-included approach won me over.",
                content=(
                    "Django's ORM, admin panel and built-in auth save weeks of setup time on every "
                    "new project. Here's what stood out after using it in production for a year.\n\n"
                    "The admin panel alone means I rarely need to build internal tooling from scratch — "
                    "it's usually enough to register a model and move on to the actual feature work."
                ),
                is_published=True,
            )
            Post.objects.create(
                title="5 Tips for Writing Cleaner REST APIs",
                slug="5-tips-cleaner-rest-apis",
                excerpt="Small conventions that make APIs easier to consume and maintain.",
                content=(
                    "Consistent naming, predictable error shapes and good pagination defaults go a "
                    "long way. Here are five habits I try to follow on every API I build.\n\n"
                    "1. Version your endpoints from day one.\n"
                    "2. Return consistent error objects, not raw strings.\n"
                    "3. Paginate anything that can grow unbounded.\n"
                    "4. Document as you build, not after.\n"
                    "5. Keep serializers thin — logic belongs in the model or a service layer."
                ),
                is_published=True,
            )
            self.stdout.write(self.style.SUCCESS("Created sample blog posts"))

        self.stdout.write(self.style.SUCCESS("Seeding complete. Edit this data anytime from /admin/"))
