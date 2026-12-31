(function () {
  const chapters = window.SYSTEM_DESIGN_CHAPTERS || [];
  let current = 0;
  const sidebar = document.querySelector(".sidebar");
  const nav = document.querySelector(".nav-list");
  const content = document.querySelector("#lesson");
  const progressBar = document.querySelector(".progress-bar");
  const progressText = document.querySelector(".progress-text");
  const searchInput = document.querySelector("#search");
  const searchResults = document.querySelector("#search-results");
  const toast = document.querySelector("#toast");

  function escapeHtml(value) {
    return value.replace(/[&<>"']/g, function (char) {
      return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[char];
    });
  }

  function buildNav() {
    nav.innerHTML = chapters.map(function (chapter, index) {
      return '<li><button type="button" data-index="' + index + '" class="' + (index === current ? "active" : "") + '">' +
        '<span class="nav-number">' + (index + 1) + '</span><span>' + escapeHtml(chapter.shortTitle) + '</span></button></li>';
    }).join("");
  }

  function loadProgress() {
    const saved = JSON.parse(localStorage.getItem("systemDesignGuideProgress") || "{}");
    const visited = chapters.reduce(function (count, chapter, index) {
      return count + (saved[index] ? 1 : 0);
    }, 0);
    progressBar.style.width = (visited / chapters.length * 100) + "%";
    progressText.textContent = visited + "/" + chapters.length;
  }

  function markVisited(index) {
    const saved = JSON.parse(localStorage.getItem("systemDesignGuideProgress") || "{}");
    saved[index] = true;
    localStorage.setItem("systemDesignGuideProgress", JSON.stringify(saved));
    loadProgress();
  }

  function showChapter(index, updateHistory) {
    if (index < 0 || index >= chapters.length) return;
    current = index;
    const chapter = chapters[index];
    content.innerHTML =
      '<div class="lesson-kicker">Chapter ' + String(index + 1).padStart(2, "0") + '</div>' +
      chapter.html +
      '<div class="lesson-footer">' +
      (index > 0 ? '<button class="lesson-nav" data-go="' + (index - 1) + '"><span>Previous</span><strong>' + escapeHtml(chapters[index - 1].shortTitle) + '</strong></button>' : '<div></div>') +
      (index < chapters.length - 1 ? '<button class="lesson-nav next" data-go="' + (index + 1) + '"><span>Next</span><strong>' + escapeHtml(chapters[index + 1].shortTitle) + '</strong></button>' : '<button class="lesson-nav next" data-go="0"><span>Finished</span><strong>Back to start</strong></button>') +
      '</div>';
    buildNav();
    markVisited(index);
    sidebar.classList.remove("open");
    content.scrollIntoView({ behavior: "smooth", block: "start" });
    if (updateHistory !== false) history.replaceState(null, "", "#chapter-" + (index + 1));
  }

  nav.addEventListener("click", function (event) {
    const button = event.target.closest("button[data-index]");
    if (button) showChapter(Number(button.dataset.index));
  });

  content.addEventListener("click", function (event) {
    const button = event.target.closest("button[data-go]");
    if (button) {
      showChapter(Number(button.dataset.go));
      return;
    }

    const internalLink = event.target.closest('a[href$=".md"]');
    if (internalLink) {
      const match = internalLink.getAttribute("href").match(/^(\d+)-/);
      if (match) {
        event.preventDefault();
        showChapter(Number(match[1]));
      }
    }
  });

  document.querySelector("#theme-toggle").addEventListener("click", function () {
    const dark = document.documentElement.dataset.theme === "dark";
    document.documentElement.dataset.theme = dark ? "light" : "dark";
    localStorage.setItem("systemDesignGuideTheme", dark ? "light" : "dark");
  });

  const savedTheme = localStorage.getItem("systemDesignGuideTheme");
  if (savedTheme === "dark") document.documentElement.dataset.theme = "dark";

  document.querySelector("#menu-toggle").addEventListener("click", function () {
    sidebar.classList.toggle("open");
  });

  document.querySelector("#copy-link").addEventListener("click", function () {
    navigator.clipboard && navigator.clipboard.writeText(location.href);
    toast.textContent = "Link copied";
    toast.classList.add("show");
    setTimeout(function () { toast.classList.remove("show"); }, 1600);
  });

  searchInput.addEventListener("input", function () {
    const query = searchInput.value.trim().toLowerCase();
    if (!query) {
      searchResults.classList.remove("open");
      searchResults.innerHTML = "";
      return;
    }
    const matches = [];
    const source = document.createElement("div");
    chapters.forEach(function (chapter, index) {
      source.innerHTML = chapter.html;
      const plain = source.textContent.replace(/\s+/g, " ");
      if ((chapter.shortTitle + " " + plain).toLowerCase().includes(query)) {
        const position = plain.toLowerCase().indexOf(query);
        const start = Math.max(0, position - 45);
        matches.push({ index:index, title:chapter.shortTitle, excerpt:plain.slice(start, start + 150) });
      }
    });
    searchResults.innerHTML = matches.slice(0, 12).map(function (match) {
      return '<button class="search-result" data-result="' + match.index + '"><strong>' + escapeHtml(match.title) + '</strong><span>' + escapeHtml(match.excerpt) + '</span></button>';
    }).join("") || '<div class="search-result"><strong>No matches</strong></div>';
    searchResults.classList.add("open");
  });

  searchResults.addEventListener("click", function (event) {
    const button = event.target.closest("[data-result]");
    if (!button) return;
    showChapter(Number(button.dataset.result));
    searchInput.value = "";
    searchResults.classList.remove("open");
  });

  document.addEventListener("click", function (event) {
    if (!event.target.closest(".search-wrap")) searchResults.classList.remove("open");
  });

  window.addEventListener("hashchange", function () {
    const hash = location.hash.match(/chapter-(\d+)/);
    if (hash) {
      showChapter(Math.max(0, Math.min(chapters.length - 1, Number(hash[1]) - 1)), false);
    }
  });

  const hash = location.hash.match(/chapter-(\d+)/);
  showChapter(hash ? Math.max(0, Math.min(chapters.length - 1, Number(hash[1]) - 1)) : 0, false);
})();
