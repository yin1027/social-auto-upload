"""
Unit tests for social-auto-upload CLI core modules.

These tests use synthetic data and mocks - no external dependencies required.
"""

import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from cli_anything.social_auto_upload.core.project import Project
from cli_anything.social_auto_upload.core.session import Session, SessionManager
from cli_anything.social_auto_upload.core.upload import UploadTask, UploadManager


class TestProject:
    """Tests for Project class."""

    def test_project_init(self, tmp_path):
        """Test Project initialization."""
        project = Project(tmp_path)
        assert project.base_dir == tmp_path
        assert project.cookies_dir == tmp_path / "cookies"
        assert project.video_dir == tmp_path / "videoFile"
        assert project.db_dir == tmp_path / "db"

    def test_get_account_file(self, tmp_path):
        """Test account file path generation."""
        project = Project(tmp_path)
        account_file = project.get_account_file("douyin", "test_account")
        assert account_file == tmp_path / "cookies" / "douyin_test_account.json"

    def test_list_accounts(self, tmp_path):
        """Test account listing."""
        # Create mock cookie files
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()
        (cookies_dir / "douyin_account1.json").touch()
        (cookies_dir / "douyin_account2.json").touch()
        (cookies_dir / "tiktok_account1.json").touch()

        project = Project(tmp_path)
        accounts = project.list_accounts()

        assert len(accounts) == 3
        platforms = [a["platform"] for a in accounts]
        assert "douyin" in platforms
        assert "tiktok" in platforms

    def test_list_accounts_filtered(self, tmp_path):
        """Test platform filtering."""
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()
        (cookies_dir / "douyin_account1.json").touch()
        (cookies_dir / "douyin_account2.json").touch()
        (cookies_dir / "tiktok_account1.json").touch()

        project = Project(tmp_path)
        accounts = project.list_accounts(platform="douyin")

        assert len(accounts) == 2
        assert all(a["platform"] == "douyin" for a in accounts)

    def test_is_configured(self, tmp_path):
        """Test configuration check."""
        project = Project(tmp_path)
        assert not project.is_configured()

        # Create conf.py
        (tmp_path / "conf.py").touch()
        assert project.is_configured()

    def test_get_config(self, tmp_path):
        """Test configuration reading."""
        project = Project(tmp_path)

        # No config file
        config = project.get_config()
        assert config == {}

        # With config file
        config_content = '''
BASE_DIR = "/test/path"
XHS_SERVER = "http://127.0.0.1:11901"
LOCAL_CHROME_PATH = "C:/Chrome/chrome.exe"
'''
        with open(tmp_path / "conf.py", "w") as f:
            f.write(config_content)

        config = project.get_config()
        assert config["BASE_DIR"] == "/test/path"
        assert config["XHS_SERVER"] == "http://127.0.0.1:11901"


class TestSession:
    """Tests for Session class."""

    def test_session_init(self, tmp_path):
        """Test Session initialization."""
        cookie_file = tmp_path / "cookies" / "douyin_test.json"
        session = Session("douyin", "test", cookie_file)

        assert session.platform == "douyin"
        assert session.account_name == "test"
        assert session.cookie_file == cookie_file
        assert isinstance(session.created_at, datetime)

    def test_session_is_valid(self, tmp_path):
        """Test cookie validity check."""
        cookie_file = tmp_path / "cookies" / "douyin_test.json"
        session = Session("douyin", "test", cookie_file)

        # No file
        assert not session.is_valid()

        # With empty file
        cookie_file.parent.mkdir()
        cookie_file.touch()
        assert not session.is_valid()

        # With valid cookies
        cookies = {"name": "test_cookie", "value": "test_value"}
        with open(cookie_file, "w") as f:
            json.dump(cookies, f)
        assert session.is_valid()

    def test_session_load_cookies(self, tmp_path):
        """Test cookie loading."""
        cookie_file = tmp_path / "cookies" / "douyin_test.json"
        cookie_file.parent.mkdir()

        cookies = {"name": "test_cookie", "value": "test_value"}
        with open(cookie_file, "w") as f:
            json.dump(cookies, f)

        session = Session("douyin", "test", cookie_file)
        loaded = session.load_cookies()

        assert loaded == cookies

    def test_session_save_cookies(self, tmp_path):
        """Test cookie saving."""
        cookie_file = tmp_path / "cookies" / "douyin_test.json"
        session = Session("douyin", "test", cookie_file)

        cookies = {"name": "test_cookie", "value": "test_value"}
        result = session.save_cookies(cookies)

        assert result is True
        assert cookie_file.exists()

        with open(cookie_file, "r") as f:
            loaded = json.load(f)
        assert loaded == cookies

    def test_session_to_dict(self, tmp_path):
        """Test session serialization."""
        cookie_file = tmp_path / "cookies" / "douyin_test.json"
        session = Session("douyin", "test", cookie_file)

        data = session.to_dict()

        assert data["platform"] == "douyin"
        assert data["account_name"] == "test"
        assert data["cookie_file"] == str(cookie_file)
        assert "created_at" in data


class TestSessionManager:
    """Tests for SessionManager class."""

    def test_get_session(self, tmp_path):
        """Test session retrieval."""
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()

        manager = SessionManager(cookies_dir)
        session = manager.get_session("douyin", "test")

        assert session.platform == "douyin"
        assert session.account_name == "test"
        assert session.cookie_file == cookies_dir / "douyin_test.json"

    def test_list_sessions(self, tmp_path):
        """Test session listing."""
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()
        (cookies_dir / "douyin_a1.json").touch()
        (cookies_dir / "douyin_a2.json").touch()
        (cookies_dir / "tiktok_a1.json").touch()

        manager = SessionManager(cookies_dir)
        sessions = manager.list_sessions()

        assert len(sessions) == 3

    def test_list_sessions_by_platform(self, tmp_path):
        """Test platform filtering."""
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()
        (cookies_dir / "douyin_a1.json").touch()
        (cookies_dir / "douyin_a2.json").touch()
        (cookies_dir / "tiktok_a1.json").touch()

        manager = SessionManager(cookies_dir)
        sessions = manager.list_sessions_by_platform("douyin")

        assert len(sessions) == 2
        assert all(s.platform == "douyin" for s in sessions)

    def test_delete_session(self, tmp_path):
        """Test session deletion."""
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()
        cookie_file = cookies_dir / "douyin_test.json"
        cookie_file.touch()

        manager = SessionManager(cookies_dir)
        result = manager.delete_session("douyin", "test")

        assert result is True
        assert not cookie_file.exists()


class TestUploadTask:
    """Tests for UploadTask class."""

    def test_upload_task_init(self, tmp_path):
        """Test UploadTask initialization."""
        video_file = tmp_path / "video.mp4"
        task = UploadTask(
            platform="douyin",
            account_name="test",
            video_file=video_file,
            title="Test Video",
            tags=["tag1", "tag2"]
        )

        assert task.platform == "douyin"
        assert task.account_name == "test"
        assert task.video_file == video_file
        assert task.title == "Test Video"
        assert task.tags == ["tag1", "tag2"]
        assert task.status == "pending"

    def test_upload_task_to_dict(self, tmp_path):
        """Test task serialization."""
        video_file = tmp_path / "video.mp4"
        task = UploadTask(
            platform="douyin",
            account_name="test",
            video_file=video_file
        )

        data = task.to_dict()

        assert data["platform"] == "douyin"
        assert data["account_name"] == "test"
        assert data["status"] == "pending"
        assert "created_at" in data


class TestUploadManager:
    """Tests for UploadManager class."""

    def test_upload_manager_init(self, tmp_path):
        """Test UploadManager initialization."""
        manager = UploadManager(tmp_path)

        assert manager.base_dir == tmp_path
        assert manager.video_dir == tmp_path / "videoFile"
        assert manager.cookies_dir == tmp_path / "cookies"

    def test_create_task(self, tmp_path):
        """Test task creation."""
        video_dir = tmp_path / "videoFile"
        video_dir.mkdir()
        video_file = video_dir / "test.mp4"
        video_file.touch()

        manager = UploadManager(tmp_path)
        task = manager.create_task(
            platform="douyin",
            account_name="test",
            video_file="test.mp4",
            title="Test"
        )

        assert task.platform == "douyin"
        assert task.account_name == "test"
        assert task.video_file == video_file

    def test_validate_task(self, tmp_path):
        """Test task validation."""
        video_dir = tmp_path / "videoFile"
        video_dir.mkdir()
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()

        # Create files
        video_file = video_dir / "test.mp4"
        video_file.touch()
        cookie_file = cookies_dir / "douyin_test.json"
        cookie_file.touch()

        manager = UploadManager(tmp_path)
        task = manager.create_task("douyin", "test", "test.mp4")

        errors = manager.validate_task(task)
        assert len(errors) == 0

    def test_validate_task_missing_video(self, tmp_path):
        """Test validation with missing video."""
        cookies_dir = tmp_path / "cookies"
        cookies_dir.mkdir()
        cookie_file = cookies_dir / "douyin_test.json"
        cookie_file.touch()

        manager = UploadManager(tmp_path)
        task = UploadTask("douyin", "test", tmp_path / "nonexistent.mp4")

        errors = manager.validate_task(task)
        assert len(errors) == 1
        assert "not found" in errors[0].lower()

    def test_validate_task_missing_cookie(self, tmp_path):
        """Test validation with missing cookie."""
        video_dir = tmp_path / "videoFile"
        video_dir.mkdir()
        video_file = video_dir / "test.mp4"
        video_file.touch()

        manager = UploadManager(tmp_path)
        task = manager.create_task("douyin", "test", "test.mp4")

        errors = manager.validate_task(task)
        assert len(errors) == 1
        assert "cookie" in errors[0].lower()

    def test_get_supported_platforms(self, tmp_path):
        """Test platform list."""
        manager = UploadManager(tmp_path)
        platforms = manager.get_supported_platforms()

        assert "douyin" in platforms
        assert "tencent" in platforms
        assert "tiktok" in platforms
        assert "kuaishou" in platforms

    def test_get_video_files(self, tmp_path):
        """Test video file listing."""
        video_dir = tmp_path / "videoFile"
        video_dir.mkdir()
        (video_dir / "video1.mp4").touch()
        (video_dir / "video2.mp4").touch()
        (video_dir / "image.png").touch()  # Not a video

        manager = UploadManager(tmp_path)
        videos = manager.get_video_files()

        assert len(videos) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
