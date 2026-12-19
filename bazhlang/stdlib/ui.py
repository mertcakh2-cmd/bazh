"""Declarative UI component descriptions.

This module defines UI data structures. It does not create native windows
until a supported GUI backend is connected.
"""

from dataclasses import dataclass, field

@dataclass
class Component:
    kind: str
    text: str = ""
    properties: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

def window(title="Bazh App", width=800, height=600):
    return Component("window", title, {
        "width": int(width),
        "height": int(height)
    })

def button(text, on_click=None):
    return Component("button", text, {"on_click": on_click})

def label(text):
    return Component("label", str(text))

def panel(*children):
    return Component("panel", children=list(children))

def textbox(placeholder="Type here"):
    return Component("textbox", properties={"placeholder": placeholder})

def render_tree(component, depth=0):
    if not isinstance(component, Component):
        raise TypeError("Expected a Bazh UI Component")
    output = "  " * depth + component.kind + ": " + component.text
    for child in component.children:
        output += "\n" + render_tree(child, depth + 1)
    return output
