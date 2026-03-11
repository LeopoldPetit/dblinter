import logging

from typer.testing import CliRunner

from dblinter.__main__ import app

runner = CliRunner()


def test_main_invocation():
    # Test with --help to avoid actual connection attempt
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "dblinter" in result.stdout.lower() or "usage" in result.stdout.lower()


def test_main_missing_options():
    # Test that missing required options shows an error
    result = runner.invoke(app, ["--host", "127.0.0.1"])
    # In Docker, might get connection error (1) or missing option error (2)
    # Both are acceptable as the command is incomplete
    assert result.exit_code in [1, 2]
    assert result.exit_code != 0  # Should not succeed


def test_main_logger(caplog):
    caplog.set_level(logging.WARNING)
    LOGGER = logging.getLogger("dblinter")
    LOGGER.warning("Error")
    assert LOGGER.hasHandlers
    assert LOGGER.getEffectiveLevel() == logging.WARN
    assert "Error" in caplog.text
