document.addEventListener('DOMContentLoaded', () => {

 /* ---- Dark/light theme toggle ---- */
const themeToggle = document.getElementById('themeToggle');
const themeThumbIcon = document.getElementById('themeThumbIcon');

if (themeToggle && themeThumbIcon) {
  const updateToggleUI = () => {
    const isLight = document.documentElement.getAttribute('data-theme') === 'light';
    themeThumbIcon.textContent = isLight ? '☀️' : '🌙';
  };

  updateToggleUI();

  themeToggle.addEventListener('click', () => {
    const isLight = document.documentElement.getAttribute('data-theme') === 'light';
    
    if (isLight) {
      document.documentElement.removeAttribute('data-theme');
      localStorage.setItem('theme', 'dark');
    } else {
      document.documentElement.setAttribute('data-theme', 'light');
      localStorage.setItem('theme', 'light');
    }

    updateToggleUI();
  });
}

  /* ---- Mobile nav menu toggle ---- */
  const menuToggle = document.getElementById('menuToggle');
  const navLinks = document.getElementById('navLinks');
  if (menuToggle && navLinks) {
    menuToggle.addEventListener('click', () => navLinks.classList.toggle('is-open'));
    navLinks.querySelectorAll('a').forEach(link =>
      link.addEventListener('click', () => navLinks.classList.remove('is-open'))
    );
  }

  /* ---- Animate skill bars into view ---- */
  const bars = document.querySelectorAll('.skill-bar__fill');
  const barObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        el.style.width = el.dataset.width + '%';
        barObserver.unobserve(el);
      }
    });
  }, { threshold: 0.3 });
  bars.forEach(bar => barObserver.observe(bar));

});
// Rotating role typing animation
document.addEventListener('DOMContentLoaded', function () {
  const roles = ["Full-Stack Developer", "UI/UX Designer", "Web Designer", "Graphic Designer"];
  const el = document.getElementById('typedRole');
  if (!el) return;

  let roleIndex = 0, charIndex = 0, deleting = false;

  function typeLoop() {
    const current = roles[roleIndex];
    if (!deleting) {
      el.textContent = current.substring(0, charIndex + 1);
      charIndex++;
      if (charIndex === current.length) {
        deleting = true;
        setTimeout(typeLoop, 1400);
        return;
      }
    } else {
      el.textContent = current.substring(0, charIndex - 1);
      charIndex--;
      if (charIndex === 0) {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
      }
    }
    setTimeout(typeLoop, deleting ? 45 : 85);
  }
  typeLoop();
});
