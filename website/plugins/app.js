const container = document.querySelector("#plugins");
const search = document.querySelector("#search");
let plugins = [];

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, c =>
    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])
  );
}

function render() {
  const query = (search?.value || "").toLowerCase();

  const matches = plugins.filter(p =>
    `${p.name || ""} ${p.description || ""}`.toLowerCase().includes(query)
  );

  container.innerHTML = matches.length
    ? matches.map(p => `
      <article class="plugin">
        <span class="tag">PLUGIN · ${escapeHTML(p.version || "unknown")}</span>
        <h3>${escapeHTML(p.name)}</h3>
        <p>${escapeHTML(p.description)}</p>
        <a href="${escapeHTML(p.repository || "https://github.com/mertcakh2-cmd/bazh")}">View source ↗</a>
      </article>`).join("")
    : "<article class='plugin'>No plugins found.</article>";
}

fetch("./registry.json")
  .then(response => {
    if (!response.ok) throw new Error("Registry unavailable");
    return response.json();
  })
  .then(data => {
    plugins = Array.isArray(data) ? data : (data.plugins || []);
    render();
  })
  .catch(error => {
    console.error(error);
    container.textContent = "Could not load the plugin catalogue.";
  });

search?.addEventListener("input", render);

document.querySelector("#copy")?.addEventListener("click", async () => {
  const button = document.querySelector("#copy");
  try {
    await navigator.clipboard.writeText(
      "bazh plugin install ./plugins/example-hello"
    );
    button.textContent = "COPIED!";
  } catch {
    button.textContent = "COPY UNAVAILABLE";
  }
});
