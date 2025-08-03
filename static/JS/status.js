
document.addEventListener("DOMContentLoaded", function () {
  // Existing logic for form overlays
  document.querySelectorAll("form[data-overlay-id]").forEach((form) => {
    form.addEventListener("submit", function () {
      const overlayId = this.getAttribute("data-overlay-id");
      const overlay = document.getElementById(overlayId);
      if (overlay) {
        overlay.style.display = "flex";
      }
    });
  });

  // NEW logic for anchor links with overlay
  document.querySelectorAll("a.overlay-trigger[data-overlay-id]").forEach((link) => {
    link.addEventListener("click", function (e) {
      const overlayId = this.getAttribute("data-overlay-id");
      const overlay = document.getElementById(overlayId);
      if (overlay) {
        overlay.style.display = "flex";
      }
    });
  });
});
