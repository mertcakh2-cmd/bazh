from bazhlang.stdlib import ui

app = ui.window("My First Bazh UI", 800, 600)
app.children.append(ui.label("Welcome to Bazh!"))
app.children.append(ui.button("Click me"))

print(ui.render_tree(app))
