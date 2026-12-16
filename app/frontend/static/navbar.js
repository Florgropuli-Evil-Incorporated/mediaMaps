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

// new post pop up
const postDialog = document.getElementById("post-dialog");
const postBtn = document.getElementById("add-post-btn");

if (postDialog && postBtn) {
  const mediaSelect = document.getElementById("post-media");
  const content = document.getElementById("post-content");
  const count = document.getElementById("post-count");
  let mediaLoaded = false;

  // open, and load the media list the first time
  postBtn.addEventListener("click", async () => {
    postDialog.showModal();
    if (mediaLoaded) return;
    try {
      const res = await fetch("/api/media");
      const items = await res.json();
      mediaSelect.innerHTML = "";
      mediaSelect.append(new Option("Pick one…", ""));
      items.forEach((m) => {
        mediaSelect.append(new Option(`${m.name} (${m.releaseYear})`, m.mediaID));
      });
      mediaLoaded = true;
    } catch {
      mediaSelect.innerHTML = "";
      mediaSelect.append(new Option("Couldn't load media", ""));
    }
  });

  // close with the cancel button
  postDialog.querySelector("[data-close]").addEventListener("click", () => postDialog.close());

  // close when clicking the dark area outside the box
  postDialog.addEventListener("click", (e) => {
    if (e.target === postDialog) postDialog.close();
  });

  // live character counter
  content.addEventListener("input", () => {
    count.textContent = content.value.length;
  });
}
