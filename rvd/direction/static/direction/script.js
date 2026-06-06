// RDV Intelligent - Main JS

document.addEventListener('DOMContentLoaded', function () {

  // Dot animation (slideshow indicator)
  const dots = document.querySelectorAll('.dot');
  let currentDot = 0;

  if (dots.length > 0) {
    setInterval(() => {
      dots[currentDot].classList.remove('active');
      currentDot = (currentDot + 1) % dots.length;
      dots[currentDot].classList.add('active');
    }, 2800);
  }

  // Profile card click ripple effect
  const cards = document.querySelectorAll('.profile-card');
  cards.forEach(card => {
    card.addEventListener('click', function (e) {
      const ripple = document.createElement('span');
      ripple.style.cssText = `
        position: absolute;
        border-radius: 50%;
        background: rgba(181,113,74,0.18);
        transform: scale(0);
        animation: rippleAnim 0.5s linear;
        pointer-events: none;
        width: 120px; height: 120px;
        left: ${e.offsetX - 60}px;
        top: ${e.offsetY - 60}px;
      `;
      card.appendChild(ripple);
      setTimeout(() => ripple.remove(), 500);
    });
  });

  // Inject ripple keyframe
  const style = document.createElement('style');
  style.textContent = `
    @keyframes rippleAnim {
      to { transform: scale(2.5); opacity: 0; }
    }
  `;
  document.head.appendChild(style);

});