# tests/test_state.py
"""Tests for utils.state – the single source of truth for session-state keys.

``st.session_state`` is only available inside a Streamlit script run, so the
checks are executed through ``AppTest.from_string`` which provides a real
runtime.
"""

from streamlit.testing.v1 import AppTest

_SCRIPT = """
from utils import state

# init_state creates every canonical key with its default.
state.init_state()
assert state.get(state.ORIGINAL) is None
assert state.get(state.ENHANCED) is None
assert state.get(state.HISTORY) == []
assert state.has_image() is False

# set_value / get round-trip and has_image reflect the stored image.
state.set_value(state.ORIGINAL, 123)
assert state.get(state.ORIGINAL) == 123
assert state.has_image() is True

# history records steps with their parameters.
state.add_history("Enhance", {"method": "CLAHE"})
history = state.get(state.HISTORY)
assert len(history) == 1
assert history[0]["step"] == "Enhance"
assert history[0]["params"] == {"method": "CLAHE"}

# reset_all clears everything back to defaults.
state.reset_all()
assert state.get(state.ORIGINAL) is None
assert state.get(state.HISTORY) == []
assert state.has_image() is False

# clear_history empties the log on its own.
state.add_history("Upload")
state.clear_history()
assert state.get(state.HISTORY) == []

# resume
result = "ok"
"""


def test_state_lifecycle():
    at = AppTest.from_string(_SCRIPT, default_timeout=30)
    at.run()
    assert not at.exception, f"state script raised: {at.exception}"
