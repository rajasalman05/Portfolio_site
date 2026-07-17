document.addEventListener("DOMContentLoaded", function() {
    const canvas = document.getElementById('coding-flow-canvas');
    if (!canvas) return; // Agar canvas nahi mila to code stop ho jayega

    const ctx = canvas.getContext('2d');

    // Canvas ko screen ke size ka banayein
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;

    const letters = '01010101'; 
    const fontSize = 16;
    const columns = canvas.width / fontSize;
    const drops = [];

    // Har column ke liye drop position set karein
    for (let x = 0; x < columns; x++) {
        drops[x] = 1;
    }

    function draw() {
        // Background ko halka sa fade karein (hacker effect ke liye)
        ctx.fillStyle = "rgba(11, 17, 32, 0.05)";
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.fillStyle = "#00d4ff"; // Hacker blue color
        ctx.font = fontSize + "px monospace";

        // Loop chalayein aur text draw karein
        for (let i = 0; i < drops.length; i++) {
            const text = letters.charAt(Math.floor(Math.random() * letters.length));
            ctx.fillText(text, i * fontSize, drops[i] * fontSize);

            // Agar neeche pahunch jaye to wapis top par le aayein
            if (drops[i] * fontSize > canvas.height && Math.random() > 0.975) {
                drops[i] = 0;
            }
            drops[i]++;
        }
    }

    // Animation speed
    setInterval(draw, 35);

    // Resize ke waqt canvas ko adjust karein
    window.addEventListener('resize', () => {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    });
});