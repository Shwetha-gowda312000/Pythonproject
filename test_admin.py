import pytest
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, module="pydantic")



from unittest.mock import patch

from Final import admin_menu


@patch("Final.approve_institute")
@patch("Final.delete_institute")
@patch("Final.view_students")
@patch("Final.view_complaints")
def test_admin_menu_choices(
    mock_view_complaints,
    mock_view_students,
    mock_delete_institute,
    mock_approve_institute,
    capsys,
):
    inputs = iter(["1", "2", "3", "4", "5"])

    with patch("builtins.input", lambda _: next(inputs)):
        admin_menu()

    mock_approve_institute.assert_called_once()
    mock_delete_institute.assert_called_once()
    mock_view_students.assert_called_once()
    mock_view_complaints.assert_called_once()

    captured = capsys.readouterr()
    assert "Logging out..." in captured.out


def test_admin_menu_invalid_choice(capsys):
    inputs = iter(["invalid", "5"])

    with patch("builtins.input", lambda _: next(inputs)):
        admin_menu()

    captured = capsys.readouterr()
    assert "Invalid choice!" in captured.out
    assert "Logging out..." in captured.out
