"""#613: commits and PRs in this repo carry no Claude Code attribution.

Sean asked for it in #613, but the rule lived only in that issue, so a session
added the Co-Authored-By trailer and the PR footer anyway: Claude Code adds them
by default. The committed `.claude/settings.json` now switches that default off,
which makes forgetting the rule free. CLAUDE.md states it too, for a reader.

`.claude/` is not in the shipped image (.dockerignore), so these skip there.
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / ".claude" / "settings.json"
CLAUDE_MD = ROOT / "CLAUDE.md"
_NOT_IN_IMAGE = "not present in the shipped image — .dockerignore excludes it"


@pytest.mark.skipif(not SETTINGS.exists(), reason=_NOT_IN_IMAGE)
def test_the_committed_settings_turn_attribution_off():
    attribution = json.loads(SETTINGS.read_text())["attribution"]
    # The object form, not `false`: older Claude Code versions reject a boolean
    # here and then skip the whole settings file, permissions and hooks included.
    assert isinstance(attribution, dict)
    assert attribution["commit"] == ""
    assert attribution["pr"] == ""
    assert attribution["sessionUrl"] is False


@pytest.mark.skipif(not CLAUDE_MD.exists(), reason=_NOT_IN_IMAGE)
def test_claude_md_states_the_rule():
    assert "No Claude Code attribution" in CLAUDE_MD.read_text()
