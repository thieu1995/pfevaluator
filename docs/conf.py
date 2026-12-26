"""Sphinx settings for local builds and Read the Docs."""

from pfevaluator import __version__

project = "pfevaluator"
author = "Thieu Nguyen"
copyright = "2021–2026, Thieu Nguyen"
version = release = __version__
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.doctest",
    "sphinx.ext.mathjax",
    "sphinx.ext.viewcode",
]
exclude_patterns = ["_build"]
html_theme = "sphinx_rtd_theme"
html_title = f"{project} {version}"
html_theme_options = {"navigation_depth": 3, "collapse_navigation": False}
autodoc_typehints = "none"
autodoc_member_order = "bysource"
html_static_path = ["_static"]
html_css_files = ["guide.css"]
