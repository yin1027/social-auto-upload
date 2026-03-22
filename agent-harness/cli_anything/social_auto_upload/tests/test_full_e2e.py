"""
E2E tests for social-auto-upload CLI.

These tests verify the CLI commands work correctly with the actual package.
Requires: pip install -e . and running from project root with conf.py available
"""

import json
import os
import sys
import subprocess
from pathlib import Path

import pytest


def _resolve_cli(name: str) -> str:
    """
    Resolve CLI command path for testing.

    Returns the CLI name that should be available in PATH after installation.
    """
    # Check if we should test installed version
    force_installed = os.environ.get("CLI_ANYTHING_FORCE_INSTALLED", "0") == "1"
    if force_installed:
        return name
    # For local testing, use python -m
    return f"python -m cli_anything.social_auto_upload.{name.replace('-', '_')}_cli"


# Check if conf module is available for E2E tests
try:
    from conf import BASE_DIR
    E2E_AVAILABLE = True
except ImportError:
    E2E_AVAILABLE = False


class TestCLISubprocess:
    """Test CLI via subprocess - verifies installed command."""

    @pytest.fixture(autouse=True)
    def check_installation(self):
        """Check if package is installed and conf is available."""
        if not E2E_AVAILABLE:
            pytest.skip("E2E tests require running from project root with conf.py")

    def test_cli_exists(self):
        """Test that CLI command exists in PATH."""
        result = subprocess.run(
            ["where" if sys.platform == "win32" else "which", "cli-anything-social-auto-upload"],
            capture_output=True,
            shell=True
        )
        assert result.returncode == 0 or sys.platform == "win32"

    def test_cli_help(self):
        """Test CLI help output."""
        result = subprocess.run(
            ["cli-anything-social-auto-upload", "--help"],
            capture_output=True,
            text=True,
            shell=True
        )
        assert result.returncode == 0
        assert "social-auto-upload" in result.stdout.lower()


@pytest.mark.skipif(not E2E_AVAILABLE, reason="Requires conf.py in project root")
class TestCLIIntegration:
    """Integration tests using CLI runner."""

    def test_platforms_command(self):
        """Test platforms listing."""
        from cli_anything.social_auto_upload.social_auto_upload_cli import platforms
        from click.testing import CliRunner

        runner = CliRunner()
        result = runner.invoke(platforms)

        assert result.exit_code == 0
        assert "douyin" in result.output.lower()
        assert "tiktok" in result.output.lower()

    def test_info_command(self):
        """Test platform info command."""
        from cli_anything.social_auto_upload.social_auto_upload_cli import info
        from click.testing import CliRunner

        runner = CliRunner()
        result = runner.invoke(info, ["douyin"])

        assert result.exit_code == 0
        assert "douyin" in result.output.lower()

    def test_status_command(self):
        """Test status command."""
        from cli_anything.social_auto_upload.social_auto_upload_cli import status
        from click.testing import CliRunner

        runner = CliRunner()
        result = runner.invoke(status)

        # Should work even without directories
        assert result.exit_code == 0


@pytest.mark.skipif(not E2E_AVAILABLE, reason="Requires conf.py in project root")
class TestAccountCommands:
    """Test account management commands."""

    def test_account_list_empty(self):
        """Test account list with no accounts."""
        from cli_anything.social_auto_upload.social_auto_upload_cli import account
        from click.testing import CliRunner

        runner = CliRunner()
        result = runner.invoke(account, ["list"])

        # Should handle empty directory gracefully
        assert result.exit_code == 0


@pytest.mark.skipif(not E2E_AVAILABLE, reason="Requires conf.py in project root")
class TestUploadCommands:
    """Test upload command validation."""

    def test_upload_validation_missing_args(self):
        """Test upload command with missing arguments."""
        from cli_anything.social_auto_upload.social_auto_upload_cli import upload
        from click.testing import CliRunner

        runner = CliRunner()

        # Missing arguments
        result = runner.invoke(upload, ["video"])
        assert result.exit_code != 0

    def test_upload_validation_invalid_platform(self):
        """Test upload with invalid platform."""
        from cli_anything.social_auto_upload.social_auto_upload_cli import upload
        from click.testing import CliRunner

        runner = CliRunner()

        result = runner.invoke(upload, [
            "video",
            "invalid_platform",
            "account",
            "video.mp4"
        ])
        assert result.exit_code != 0


@pytest.mark.skipif(not E2E_AVAILABLE, reason="Requires conf.py in project root")
class TestLoginCommands:
    """Test login commands."""

    def test_login_start_invalid_platform(self):
        """Test login with invalid platform."""
        from cli_anything.social_auto_upload.social_auto_upload_cli import login
        from click.testing import CliRunner

        runner = CliRunner()

        result = runner.invoke(login, ["start", "invalid_platform", "account"])
        assert result.exit_code != 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
