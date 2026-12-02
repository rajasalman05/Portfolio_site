from datetime import date
from django.core.management.base import BaseCommand
from core.models import Profile, Skill, Project, Experience, Education, Post, SkillCategory


class Command(BaseCommand):
    help = "Seed the database with real portfolio data so the site is not empty."

    def handle(self, *args, **options):
        if not Profile.objects.exists():
            Profile.objects.create(
                full_name="Raja Salman Nadeem",
                role_title="Full-Stack Developer & UI/UX Designer",
                tagline="I build fast, reliable web and mobile apps end to end.",
                bio=(
                    "I am Raja Salman Nadeem, a Full-Stack Developer, UI/UX & Graphic Designer with a "
                    "strong passion for AI and Data Science. I craft visually striking user interfaces, "
                    "design custom graphic branding, and engineer scalable web applications powered by "
                    "intelligent, data-driven systems."
                ),
                email="raja.salman@example.com",
                location="Karachi, Pakistan",
                github_url="https://github.com/rajasalman05",
                linkedin_url="https://www.linkedin.com/in/raja-salman-nadeem-595202327",
                twitter_url="",
                years_experience=2,
            )
            self.stdout.write(self.style.SUCCESS("Created profile"))
        else:
            self.stdout.write(self.style.WARNING(
                "Profile already exists - skipped. If your Twitter link is still a placeholder, "
                "clear it manually in /admin/."
            ))

        if not Skill.objects.exists():
            sample_skills = [
                ("Python", SkillCategory.LANGUAGE, 85),
                ("HTML5", SkillCategory.FRONTEND, 75),
                ("Frontend Development", SkillCategory.FRONTEND, 80),
                ("Backend Development", SkillCategory.BACKEND, 80),
                ("Django", SkillCategory.BACKEND, 95),
                ("SQL / PostgreSQL", SkillCategory.DATABASE, 80),
                ("Supabase", SkillCategory.DATABASE, 80),
                ("Git / GitHub", SkillCategory.TOOLS, 80),
                ("Render", SkillCategory.TOOLS, 90),
                ("Wordpress", SkillCategory.TOOLS, 90),
                ("XAMPP", SkillCategory.TOOLS, 80),
                ("IT & Web Development", SkillCategory.PROFESSIONAL, 95),
                ("Figma", SkillCategory.PROFESSIONAL, 90),
                ("UI/UX Designing", SkillCategory.PROFESSIONAL, 80),
                ("Graphic Designing", SkillCategory.PROFESSIONAL, 80),
                ("Database & SQL", SkillCategory.PROFESSIONAL, 80),
                ("Data Science", SkillCategory.PROFESSIONAL, 85),
                ("Artificial Intelligence Chatbots", SkillCategory.PROFESSIONAL, 85),
                ("Problem-Solving", SkillCategory.PROFESSIONAL, 80),
                ("Communication Skills", SkillCategory.PROFESSIONAL, 80),
                ("Responsive Web Design", SkillCategory.PROFESSIONAL, 80),
                ("MS Office", SkillCategory.PROFESSIONAL, 90),
            ]
            for i, (name, cat, prof) in enumerate(sample_skills):
                Skill.objects.create(name=name, category=cat, proficiency=prof, order=i)
            self.stdout.write(self.style.SUCCESS("Created skills"))

        if not Project.objects.exists():
            Project.objects.create(
                title="Educational Guidance Center (EGC)",
                slug="egc-coaching-center-platform",
                short_description="Full-featured Django platform for a coaching center, built mobile-first.",
                description=(
                    "A full-featured Django website built for a real coaching center, designed mobile-first "
                    "since 95% of its traffic comes from phones. Includes a self-registration student portal "
                    "with auto-generated login credentials emailed on signup, a duplicate-prevention admission "
                    "system (one child per NIC/B-Form), a login-gated book and recorded-lecture library, and "
                    "live fees, attendance, and results tracking. Later converted into an installable PWA with "
                    "a branded splash screen, and deployed live on a custom domain."
                ),
                tech_stack="Django, PostgreSQL, PWA, Render",
                github_url="",
                live_url="https://egc-website.onrender.com",
                featured=True,
                order=0,
            )
            Project.objects.create(
                title="Raja Store",
                slug="raja-store-ecommerce",
                short_description="Dark, premium-themed e-commerce platform for a general online store.",
                description=(
                    "A dark, premium-themed online store for a general Pakistani retailer spanning "
                    "electronics, earbuds, fashion, and gadgets. Built a React frontend matching a custom "
                    "violet-neon brand identity, backed by a Django REST API and PostgreSQL, with an admin "
                    "dashboard, coupon system, and WhatsApp-based order flow - structured to plug in online "
                    "payment gateways as the store scales beyond cash on delivery."
                ),
                tech_stack="React, Django REST Framework, PostgreSQL",
                github_url="",
                live_url="",
                featured=True,
                order=1,
            )
            Project.objects.create(
                title="WaterLink",
                slug="waterlink-delivery-app",
                short_description="On-demand water delivery app connecting customers with RO plant vendors.",
                description=(
                    "A mobile ordering platform connecting customers with RO plant vendors, designed across "
                    "40 Figma screens covering vendor, customer, and admin roles. Built with Flutter on the "
                    "frontend and Django REST Framework on the backend, with JWT auth, Google Maps integration "
                    "for supplier discovery, Firebase push notifications, and Cloudinary-hosted product imagery."
                ),
                tech_stack="Flutter, Django REST Framework, Firebase, Google Maps API",
                github_url="",
                live_url="",
                featured=True,
                order=2,
            )
            self.stdout.write(self.style.SUCCESS(
                "Created projects - go to /admin/ to upload a screenshot image for each one"
            ))

        if not Experience.objects.exists():
            Experience.objects.create(
                role="Freelance Full-Stack Developer",
                company="Educational Guidance Center (EGC)",
                location="Karachi, Pakistan",
                start_date=date(2026, 1, 1),
                end_date=None,
                description=(
                    "Designed and built a full Django-based coaching center platform end to end - admissions, "
                    "student/teacher portals, fees and attendance tracking, and a PWA app shell."
                ),
                order=0,
            )
            Experience.objects.create(
                role="Freelance Full-Stack Developer",
                company="Raja Store",
                location="Remote",
                start_date=date(2026, 1, 1),
                end_date=None,
                description=(
                    "Built a full e-commerce platform with a React frontend and Django REST API backend, "
                    "including an admin dashboard, coupons, and WhatsApp order integration."
                ),
                order=1,
            )
            Experience.objects.create(
                role="Mobile & Backend Developer",
                company="WaterLink",
                location="Remote",
                start_date=date(2026, 1, 1),
                end_date=None,
                description=(
                    "Developed a Flutter mobile app and Django REST backend for a water delivery service, "
                    "covering vendor, customer, and admin flows across a 40-screen Figma design."
                ),
                order=2,
            )
            self.stdout.write(self.style.SUCCESS(
                "Created experience entries - adjust the start dates in /admin/ to match reality"
            ))

        if not Education.objects.exists():
            Education.objects.create(
                degree="B.Sc in Data Science",
                institution="DHA Suffa University",
                start_date=date(2026, 1, 1),
                end_date=None,
                description=(
                    "Combining university-level computer science fundamentals with hands-on technical "
                    "execution. Focused on core software engineering principles, database architectures, "
                    "user-centric interface design, and exploring data science and AI applications."
                ),
                order=0,
            )
            Education.objects.create(
                degree="HSSC in Pre-Engineering",
                institution="Allama Iqbal Govt Boys Science College",
                start_date=date(2024, 1, 1),
                end_date=date(2026, 1, 1),
                description=(
                    "Completed intermediate education specializing in advanced mathematics, physics, and "
                    "engineering logic."
                ),
                order=1,
            )
            Education.objects.create(
                degree="SSC in Science",
                institution="Iqra Tarbiyat ul Atfal And English Academy",
                start_date=date(2022, 1, 1),
                end_date=date(2024, 1, 1),
                description=(
                    "Completed secondary education with a strong focus on core scientific disciplines, "
                    "mathematics, and logical problem-solving."
                ),
                order=2,
            )
            self.stdout.write(self.style.SUCCESS("Created education"))

        self.stdout.write(self.style.SUCCESS("Seeding complete. Edit or extend anytime from /admin/"))
