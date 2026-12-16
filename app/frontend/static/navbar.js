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

// click a review card to show or hide the full text THIS IS IN HERE SO IT LOADS EVERYTIME
document.querySelectorAll(".review-card").forEach((card) => {
  card.addEventListener("click", () => card.classList.toggle("expanded"));
});

// new review pop up code PLEASEEE WORK
const postDialog = document.getElementById("post-dialog");
const postBtn = document.getElementById("add-post-btn");

if (postDialog && postBtn) {
  const mediaSearch = document.getElementById("media-search");
  const list = document.getElementById("media-results");
  const picked = document.getElementById("media-picked");
  const sourceInput = document.getElementById("media-source");
  const idInput = document.getElementById("media-external-id");
  const content = document.getElementById("post-content");
  const count = document.getElementById("post-count");
  let timer;

  // open and close
  postBtn.addEventListener("click", () => postDialog.showModal());
  postDialog.querySelector("[data-close]").addEventListener("click", () => postDialog.close());
  postDialog.addEventListener("click", (e) => {
    if (e.target === postDialog) postDialog.close(); // clicked the dark area
  });

  // search as you type, waits until typing pauses for 300ms
  mediaSearch.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const q = mediaSearch.value.trim();
      list.innerHTML = "";
      if (q.length < 2) return;
      try {
        const res = await fetch("/api/media/search?q=" + encodeURIComponent(q));
        const items = await res.json();
        if (items.length === 0) {
          const li = document.createElement("li");
          li.textContent = "No results";
          li.className = "media-none";
          list.append(li);
        }
        items.forEach((item) => {
          const li = document.createElement("li");
          const btn = document.createElement("button");
          btn.type = "button";
          btn.textContent = `${item.name}${item.year ? " (" + item.year + ")" : ""} · ${item.type}`;
          btn.addEventListener("click", () => {
            sourceInput.value = item.source;
            idInput.value = item.externalID;
            picked.textContent = "Reviewing: " + btn.textContent;
            picked.hidden = false;
            list.innerHTML = "";
            mediaSearch.value = "";
          });
          li.append(btn);
          list.append(li);
        });
      } catch {
        list.innerHTML = "";
      }
    }, 300);
  });

  // dont allow posting until something is picked
  mediaSearch.form.addEventListener("submit", (e) => {
    if (!idInput.value) {
      e.preventDefault();
      mediaSearch.focus();
      mediaSearch.placeholder = "Pick something to review first";
    }
  });

  // character counter
  content.addEventListener("input", () => {
    count.textContent = content.value.length;
  });
}
