"""Sphinx configuration for the manual template."""

import os
import sys

sys.path.insert(0, os.path.abspath("../tools"))

# -- Project ------------------------------------------------------------
# project はフォルダ名と ZIP 名に使う。英数字と . _ - だけにする。
project = "sample-app"
release = "1.0.0"
html_title = "サンプルアプリ 取扱説明書"

# -- Language -----------------------------------------------------------
language = "ja"
locale_dirs = ["locales/"]
gettext_compact = False

# -- Extensions ---------------------------------------------------------
extensions = [
    "myst_parser",
    "sphinx_design",
    "testcases",
]
myst_enable_extensions = ["colon_fence"]

# -- HTML ---------------------------------------------------------------
html_theme = "furo"
html_static_path = []
html_search_options = {"type": "ja_bigram.BigramSplitter"}

exclude_patterns = ["_build", "locales"]

# -- Test kit -----------------------------------------------------------
testcases_dir = "../tests/cases"

# testkit タグがないとき（利用者向けの manual 版）はテスト画面を出力しない
if not tags.has("testkit"):  # noqa: F821  (tags は Sphinx が conf.py に渡す)
    exclude_patterns.append("testkit.md")
