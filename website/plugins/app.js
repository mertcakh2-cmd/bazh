const container = document.querySelector("#plugins");
const search = document.querySelector("#search");
let plugins = [];

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, c =>
    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])
  );
}

function render() {
  const query = search.value.toLowerCase();
  const matches = plugins.filter(p =>
    (p.name + " " + p.description).toLowerCase().includes(query)
  );

  container.innerHTML = matches.length
    ? matches.map(p => `
      <article class="plugin">
        <span class="tag">PLUGIN · ${escapeHTML(p.version)}</span>
        <h3>${escapeHTML(p.name)}</h3>
        <p>${escapeHTML(p.description)}</p>
        <a href="https://github.com/mertcakh2-cmd/bazh">View source ↗</a>
      </article>`).join("")
    : "<article class='plugin'>No plugins found.</article>";
}

fetch("../../plugins/registry.json")
  .then(response => {
    if (!response.ok) throw new Error("Registry unavailable");
    return response.json();
  })
  .then(data => {
    plugins = data.plugins || [];
    render();
  })
  .catch(() => {
    container.textContent = "Could not load the plugin catalogue.";
  });

search.addEventListener("input", render);

document.querySelector("#copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(
      "python -m bazhlang.plugins example-hello"
    );
    document.querySelector("#copy").textContent = "COPIED!";
  } catch {
    document.querySelector("#copy").textContent = "COPY UNAVAILABLE";
  }
});
