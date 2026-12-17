"""README.md must show what the model computes."""

from pathlib import Path

import pytest

from eve_mining_yield import readme

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"


def test_readme_is_up_to_date():
    text = README.read_text(encoding="utf-8")
    new, missing = readme.render(text)
    assert not missing, "README.md has no block for %s" % missing
    assert new == text, "README.md is stale: run python -m eve_mining_yield readme"


def test_unknown_block_is_an_error():
    text = "<!-- BEGIN GENERATED nope -->\n\n<!-- END GENERATED nope -->\n"
    with pytest.raises(KeyError):
        readme.render(text)


def test_render_replaces_only_block_contents():
    text = "intro\n<!-- BEGIN GENERATED a -->\nold\n<!-- END GENERATED a -->\noutro\n"
    new, missing = readme.render(text, {"a": "|x|\n", "b": "|y|\n"})
    assert new == "intro\n<!-- BEGIN GENERATED a -->\n\n|x|\n\n<!-- END GENERATED a -->\noutro\n"
    assert missing == ["b"]
