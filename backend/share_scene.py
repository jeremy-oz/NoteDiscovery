"""
Public page for a shared Excalidraw scene (fork).

A note is shared as rendered HTML; a scene is shared as Excalidraw itself, in
view mode, so a visitor can pan and zoom but not change anything. The scene is
inlined in the page: the visitor has no session, so the page cannot call
/api/media, and nothing on it can write back.
"""

import html
import json

BUNDLE_BASE = "/static/vendor/excalidraw/"


def generate_shared_scene_html(title: str, scene_json: str, is_dark: bool, version: str) -> str:
    """Standalone view-only page for one scene. `scene_json` is the file's text."""
    try:
        scene = json.loads(scene_json) if scene_json.strip() else {}
    except ValueError:
        scene = {}
    if not isinstance(scene, dict):
        scene = {}
    # "</" must not appear inside the inline <script> block
    inline = json.dumps(scene, ensure_ascii=False).replace("</", "<\\/")
    theme = "dark" if is_dark else "light"
    background = "#121212" if is_dark else "#ffffff"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{html.escape(title)}</title>
<link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
<link rel="stylesheet" href="{BUNDLE_BASE}index.css?v={html.escape(version)}">
<style>
html, body, #scene {{ height: 100%; margin: 0; }}
body {{ background: {background}; font-family: system-ui, sans-serif; }}
#scene-error {{ padding: 2rem; color: {'#e0e0e0' if is_dark else '#333333'}; }}
</style>
</head>
<body>
<div id="scene"></div>
<script id="scene-data" type="application/json">{inline}</script>
<script type="module">
window.EXCALIDRAW_ASSET_PATH = {json.dumps(BUNDLE_BASE)};
try {{
    const lib = await import({json.dumps(BUNDLE_BASE + "excalidraw.js")});
    const scene = JSON.parse(document.getElementById('scene-data').textContent);
    const appState = {{ ...(scene.appState || {{}}) }};
    delete appState.collaborators;
    appState.viewModeEnabled = true;
    lib.createRoot(document.getElementById('scene')).render(
        lib.createElement(lib.Excalidraw, {{
            initialData: {{
                elements: Array.isArray(scene.elements) ? scene.elements : [],
                appState,
                files: scene.files || {{}},
                scrollToContent: true,
            }},
            viewModeEnabled: true,
            theme: {json.dumps(theme)},
        }})
    );
}} catch (error) {{
    console.error(error);
    const box = document.createElement('p');
    box.id = 'scene-error';
    box.textContent = 'This drawing could not be loaded.';
    document.getElementById('scene').replaceWith(box);
}}
</script>
</body>
</html>"""
