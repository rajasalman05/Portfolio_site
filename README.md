# Developer Portfolio (Django + HTML/CSS/JS)

Ek dynamic developer portfolio jisme saara content (profile, skills, projects,
experience) Django Admin se manage hota hai — code chhuye bina.

## Step 1 — Project extract karo
Zip file ko kisi folder me extract karo, phir terminal me us folder me jao:
```bash
cd portfolio_site
```

## Step 2 — Virtual environment banao
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

## Step 3 — Dependencies install karo
```bash
pip install -r requirements.txt
```

## Step 4 — Database banao (migrations)
```bash
python manage.py makemigrations
python manage.py migrate
```

## Step 5 — Admin ke liye superuser banao
```bash
python manage.py createsuperuser
```
Username, email, password daal do — yeh /admin/ login ke kaam aayega.

## Step 6 — Sample data seed karo (optional par recommended)
Isse portfolio khaali nahi dikhega — sample profile/skills/projects/experience
add ho jayenge jinhe baad me admin se edit kar sakte ho:
```bash
python manage.py seed_data
```

## Step 7 — Server chalao
```bash
python manage.py runserver
```
Browser me kholo:
- Portfolio: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/

## Step 8 — Apna content daalo
Admin panel me login karke:
1. **Profile** → apna naam, role, bio, email, photo (avatar), resume PDF, social links daalo.
3. **Projects** → title, description, tech stack (comma separated), screenshot, GitHub link, live link. "Featured" tick karoge to woh upar/highlight dikhega.
4. **Education** → degree, institution, start/end date, description. End date khaali chodoge to "Present" dikhega.
5. **Experience** → role, company, start/end date, description.
6. **Skills** → category "Professional Skill" chuno to woh "Professional Skills" column me dikhegi, baaki sab categories "Coding Skills" column me dikhti hain.
7. **Posts** (blog) → title, excerpt, content, cover image. "Is published" tick karoge tabhi wo `/blog/` page aur homepage ke "Latest Writing" section me dikhega.
8. **Contact Messages** → website ke contact form se aaye messages (name, email, phone, subject, message) yahan dikhenge (read-only).

Page refresh karte hi naya content live dikhega — koi HTML edit karne ki zaroorat nahi.

## Project structure
```
portfolio_site/
├── manage.py
├── portfolio_site/       # Django settings, main urls
├── core/                 # App: models, views, admin, urls
│   ├── models.py         # Profile, Skill, Project, Experience, ContactMessage
│   ├── admin.py
│   ├── views.py
│   └── management/commands/seed_data.py
├── templates/
│   ├── base.html
│   └── index.html
├── static/
│   ├── css/style.css     # IDE/editor-themed design
│   └── js/main.js        # typewriter effect, skill-bar animation, mobile nav
└── media/                # uploaded images/resume go here
```

## Design notes
Portfolio ka look navy-blue background (#0a1e30) aur cyan accent (#29b6f6) me
hai — top par ek fixed navbar ("Portfolio." brand + Home/About/Education/
Skills/Blog/Contact links), hero section me naam/role/bio + circular profile
photo, phir "About Me" (circular avatar + greeting + bio), "My Journey"
section me Education aur Experience side-by-side timeline ke roop me, "My
Skills" me Coding Skills aur Professional Skills do columns me progress bars
ke saath, phir Projects, Blog preview, aur ek 2-column contact form
(Name/Email/Mobile/Subject + full-width message). Fonts: Space Grotesk
(headings), Inter (body).

## Dark / Light mode
Top-right corner me 🌙/☀️ button hai. Click karte hi theme switch ho jaati
hai aur browser me (`localStorage`) yaad rakhi jaati hai, so agli baar site
khologe to last-used theme hi dikhegi. Dark mode default hai.

## Blog section
`/blog/` par saare published posts list hote hain, aur homepage ke
"Latest Writing" section me latest 3 posts ki preview dikhti hai. Naya post
likhne ke liye Admin → Posts → Add Post; title daaloge to slug auto-fill ho
jayega. `is_published` unchecked rakhoge to post draft rahega, site par nahi
dikhega.

## Deploying (production ke liye)

Project already deployment-ready hai: `gunicorn`, `whitenoise`
(static files serve karne ke liye), aur `dj-database-url` (Postgres ke liye)
requirements.txt me shamil hain, plus ek `Procfile` bhi diya hua hai.

### Railway par deploy karna
1. [railway.app](https://railway.app) par GitHub se login karo.
2. Is project ko GitHub repo me push karo (`git init && git add . && git commit -m "init"`,
   phir GitHub par naya repo bana kar push karo).
3. Railway me **New Project → Deploy from GitHub repo** select karo aur apna
   repo choose karo.
4. **+ New → Database → PostgreSQL** add karo — Railway apne aap
   `DATABASE_URL` environment variable set kar dega.
5. Project settings → **Variables** me ye env vars add karo:
   - `SECRET_KEY` → koi bhi random lambi string
   - `DEBUG` → `False`
   - `ALLOWED_HOSTS` → `.railway.app` (ya apna custom domain baad me)
   - `GEMINI_API_KEY` → AI chatbot aur resume builder ke liye (neeche "AI features" dekho)
6. Deploy hote hi Railway `Procfile` ko detect karke `release` command
   (migrations) aur `web` command (gunicorn) khud chala dega.
7. Deploy ke baad Railway ke shell/console se ek baar chalao:
   ```bash
   python manage.py createsuperuser
   python manage.py seed_data
   ```
   (`collectstatic` ab `Procfile` ki `web` command har deploy par khud chala deti hai.)

### Render par deploy karna
1. [render.com](https://render.com) par GitHub se login karo, repo push karo (jaise upar).
2. **New → Web Service** → apna repo select karo.
3. Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
4. Start command: `gunicorn portfolio_site.wsgi`
5. **New → PostgreSQL** se ek database bana lo, uska "Internal Database URL"
   copy karke web service ke environment variable `DATABASE_URL` me daal do.
6. Environment tab me `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS` add karo
   (`ALLOWED_HOSTS` me `.onrender.com` daalo), aur `GEMINI_API_KEY` bhi.
7. Deploy ke baad Render Shell se `migrate`, `createsuperuser`, `seed_data`
   chala do (jaise Railway wale step me).

### General production checklist
- `DEBUG=False` production me hamesha.
- `SECRET_KEY` kabhi bhi code me hardcode karke commit mat karo — sirf env var se.
- SQLite sirf local development ke liye theek hai; production me `DATABASE_URL`
  set karke Postgres use karo.
- Har deploy ke baad `python manage.py migrate` chalana na bhoolo (Procfile
  ka `release` step yeh automatically kar deta hai).

## AI features (chatbot + resume builder)

- **RSN Assistant chatbot** — har page par neeche right corner me. Visitors ke
  sawalon ke jawab admin ke data (profile, skills, projects, experience,
  education) se deta hai. English, Urdu aur Roman Urdu samajhta hai.
- **Resume / CV Builder** — `/resume-builder/` par. Live preview, 3 templates,
  rang, photo, "✨ Improve with AI" buttons, aur free PDF download. Data
  visitor ke browser me save hota hai.

Dono Google Gemini (free tier) use karte hain. Key sirf server par rehti hai,
browser tak kabhi nahi jati.

**Setup:**
1. https://aistudio.google.com/apikey se free key banao.
2. Local: `.env.example` ki copy `.env` naam se banao aur `GEMINI_API_KEY=`
   ke aage key paste karo (`.env` gitignore me hai, push nahi hoti).
3. Production (Railway/Render): Variables / Environment me `GEMINI_API_KEY`
   add karo.
4. Optional: `GEMINI_MODEL` (default `gemini-3.8-flash`; model na mile ya limit khatam ho to
   code khud `gemini-3.5-flash-lite` aur doosre models par chala jata hai).
5. Optional (free fallback): agar Gemini aapke server ki location par block ho (`User location is not
   supported`), to https://console.groq.com/keys se free key bana kar `GROQ_API_KEY` set karein. Gemini fail
   hone par chatbot khud Groq use karega. Check: `/api/ai-status/?test=1`.

Key na ho ya free limit khatam ho jaye to chatbot band nahi hota — basic
offline jawab deta rehta hai. Resume builder ke AI buttons tab disable ho
jate hain, baaki builder chalta rehta hai.

Spam protection: chatbot 25 messages / 10 min, resume AI 15 requests / 10 min
per visitor; contact form me honeypot + 30 second cooldown.

## Other features

- `Ctrl + K` (ya `/`) — search palette: sections, projects, posts, actions.
- `T` — dark/light theme toggle.
- Har project ka apna page `/projects/<slug>/`; projects ko tech ke hisaab se filter karo.
- Project ki image upload na ho to `static/images/projects/` ki demo image dikhti hai.
- Blog search, reading time, share buttons; custom 404 page; `sitemap.xml` aur `robots.txt`.

## Contact form kaise kaam karta hai
Form Django ko POST karta hai (`views.py` → `index` view), data
`ContactMessage` model me save hota hai, aur success/error message
`django.contrib.messages` se dikhaya jata hai — bina JS/AJAX ke bhi kaam
karta hai (progressive, dependable).


## Contact form emails (Render free plan)

Render ki free service SMTP ports block karti hai, isliye Gmail SMTP wahan nahi chalta. Contact form ab
**Resend** (HTTPS) se mail bhejta hai:

1. https://resend.com par `rajasalman044164@gmail.com` se sign up karein (free: 100 mail/din).
2. **API Keys** se key banayein.
3. Render → Environment mein `RESEND_API_KEY` = wo key.

Har message admin panel (`/admin` → Contact messages) mein bhi save hota hai, mail ho ya na ho.

## Owner dashboard (`/dashboard/`)

Apna custom admin portal, site ki theme mein. Login wahi superuser hai jo `/admin/` ka hai
(sirf staff accounts andar ja sakte hain; 5 galat password ke baad 15 minute ka wait).

- **Overview** — aaj ke page views, 7 din ke visitors, unread messages, 14 din ka chart
- **Projects** — add / edit / delete, image upload (5 MB tak), live link khali chhodo to project bina "Live demo" button ke dikhta hai
- **Messages** — contact form ke messages, read/unread, reply by email, delete
- **About me, Skills, Certifications** — website ka content yahin se badlo
- **Visitors** — page views, unique visitors, mobile %, top pages, kahan se aaye (bots aur aapki apni visits count nahi hoti; IP save nahi hota)

Deploy ke baad `python manage.py migrate` zaroor chalayein (naye `PageView` table aur projects ke liye).
