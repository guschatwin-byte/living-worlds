"""Standing rule 12: the save script refuses a message without its 'Checked against:' list."""
import importlib.util
import os

_SAVE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "save.py")
_spec = importlib.util.spec_from_file_location("lw_save_script", _SAVE)
save = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(save)

TAIL = "\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"


def test_a_message_with_its_list_passes():
    msg = "Job 16: the cards\n\nChecked against: rule 10, both sides on every card; rule 2, all invented." + TAIL
    assert save.checked_against(msg) == ""


def test_a_list_running_over_lines_passes():
    msg = "A save\n\nChecked against:\n- rule 11, taken through the ledger\n- rule 7, the bars" + TAIL
    assert save.checked_against(msg) == ""


def test_a_message_without_the_list_is_refused():
    assert "no section" in save.checked_against("Job 16: the cards\n\nSome words." + TAIL)


def test_a_list_naming_no_rule_is_refused():
    assert "names no standing rule" in save.checked_against("A save\n\nChecked against: everything." + TAIL)


def test_a_rule_named_only_after_the_list_does_not_count():
    msg = "A save\n\nChecked against: all of it.\n\nThis follows rule 10." + TAIL
    assert "names no standing rule" in save.checked_against(msg)
