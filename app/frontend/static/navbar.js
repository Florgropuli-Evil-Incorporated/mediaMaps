// Close the slide-out menu when Escape is pressed.
// Opening and closing by click is handled in CSS by the #menu-toggle checkbox.
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    const toggle = document.getElementById("menu-toggle");
    if (toggle) toggle.checked = false;
  }
});

// The search bar isn't connected yet: stop Enter from reloading the page.
document.querySelectorAll(".nav-search").forEach((form) => {
  form.addEventListener("submit", (e) => e.preventDefault());
});
