"""Sphinx documentation configuration."""

from pathlib import Path
from runpy import run_path

# -- Project information -----------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

project = "python-lokalise-api"
copyright = "2023–2026, Lokalise group, Ilya Krukowski"
author = "Lokalise group, Ilya Krukowski"

release = run_path(str(ROOT_DIR / "lokalise" / "_version.py"))["__version__"]
version = release

# -- General configuration ---------------------------------------------------

root_doc = "index"
language = "en"

extensions = []

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- HTML output -------------------------------------------------------------

html_theme = "alabaster"

html_title = "Python Lokalise API client"
html_short_title = "Lokalise API client"

html_static_path = ["_static"]
html_css_files = ["css/custom.css"]

html_show_sphinx = False

html_sidebars = {
    "index": [
        "about.html",
        "globaltoc.html",
        "links.html",
        "slim_searchbox.html",
    ],
    "**": [
        "about.html",
        "globaltoc.html",
        "relations.html",
        "links.html",
        "slim_searchbox.html",
    ],
}

html_theme_options = {
    "logo": "lok_logo_black.png",
    "github_user": "lokalise",
    "github_repo": "python-lokalise-api",
    "github_button": True,
}
