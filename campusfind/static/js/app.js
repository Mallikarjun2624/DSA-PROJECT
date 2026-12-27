// CampusFind lightweight client-side enhancements
document.addEventListener("DOMContentLoaded", () => {
  // Auto-fade flash alerts after 6 seconds for smoother UX
  const alerts = document.querySelectorAll(".flash-stack .alert");
  alerts.forEach((alert) => {
    setTimeout(() => {
      alert.style.transition = "opacity 0.4s ease";
      alert.style.opacity = "0";
      setTimeout(() => alert.remove(), 450);
    }, 6000);
  });
});
