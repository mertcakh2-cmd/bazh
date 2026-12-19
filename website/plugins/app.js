const list = document.querySelector("#plugin-list");
const search = document.querySelector("#plugin-search");

async function loadPlugins() {
    if (!list) return;

    try {
        const response = await fetch("./registry.json");
        if (!response.ok) throw new Error("Registry unavailable");

        const data = await response.json();
        const plugins = Array.isArray(data) ? data : data.plugins || [];

        function render(query = "") {
            list.replaceChildren();

            const filtered = plugins.filter(plugin =>
                JSON.stringify(plugin).toLowerCase().includes(query.toLowerCase())
            );

            if (!filtered.length) {
                list.textContent = "No plugins found.";
                return;
            }

            filtered.forEach(plugin => {
                const card = document.createElement("article");
                card.className = "plugin-card";

                const title = document.createElement("h3");
                title.textContent = plugin.name || plugin.id || "Unnamed plugin";

                const description = document.createElement("p");
                description.textContent = plugin.description || "Bazh plugin";

                const command = document.createElement("code");
                command.textContent = "bazh install " + (plugin.name || plugin.id || "");

                const button = document.createElement("button");
                button.textContent = "Copy install command";
                button.addEventListener("click", async () => {
                    await navigator.clipboard.writeText(command.textContent);
                    button.textContent = "Copied!";
                });

                card.append(title, description, command, button);
                list.appendChild(card);
            });
        }

        render();

        if (search) {
            search.addEventListener("input", () => render(search.value));
        }
    } catch (error) {
        list.textContent = "Could not load plugins. Check registry.json.";
        console.error(error);
    }
}

loadPlugins();
