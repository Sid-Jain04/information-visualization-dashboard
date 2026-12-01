fetch("header.html")
  .then(response => {
    if (!response.ok) throw new Error(`Could not load header: ${response.status}`);
    return response.text();
  })
  .then(markup => {
    const placeholder = document.getElementById("site-header");
    if (!placeholder) return;
    placeholder.outerHTML = markup;

    const currentPage = window.location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".site-nav a").forEach(link => {
      if (link.getAttribute("href") === currentPage) {
        link.setAttribute("aria-current", "page");
      }
    });
  })
  .catch(error => console.error(error));
