"""
Core module for session management.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


class Session:
    """Represents a login session for a platform account."""

    def __init__(self, platform: str, account_name: str, cookie_file: Path):
        self.platform = platform
        self.account_name = account_name
        self.cookie_file = cookie_file
        self.created_at = datetime.now()
        self.last_used = None

    def load_cookies(self) -> Optional[Dict[str, Any]]:
        """Load cookies from file."""
        if not self.cookie_file.exists():
            return None
        try:
            with open(self.cookie_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def save_cookies(self, cookies: Dict[str, Any]) -> bool:
        """Save cookies to file."""
        try:
            self.cookie_file.parent.mkdir(exist_ok=True)
            with open(self.cookie_file, "w", encoding="utf-8") as f:
                json.dump(cookies, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False

    def is_valid(self) -> bool:
        """Check if session has valid cookies."""
        cookies = self.load_cookies()
        return cookies is not None and len(cookies) > 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary."""
        return {
            "platform": self.platform,
            "account_name": self.account_name,
            "cookie_file": str(self.cookie_file),
            "created_at": self.created_at.isoformat(),
            "last_used": self.last_used.isoformat() if self.last_used else None,
            "is_valid": self.is_valid()
        }

    def __repr__(self):
        return f"Session(platform={self.platform}, account={self.account_name}, valid={self.is_valid()})"


class SessionManager:
    """Manages multiple sessions."""

    def __init__(self, cookies_dir: Path):
        self.cookies_dir = cookies_dir

    def get_session(self, platform: str, account_name: str) -> Session:
        """Get a session for an account."""
        cookie_file = self.cookies_dir / f"{platform}_{account_name}.json"
        return Session(platform, account_name, cookie_file)

    def list_sessions(self) -> List[Session]:
        """List all sessions."""
        sessions = []
        if not self.cookies_dir.exists():
            return sessions

        for cookie_file in self.cookies_dir.glob("*_*.json"):
            filename = cookie_file.stem
            if "_" not in filename:
                continue
            platform, account_name = filename.split("_", 1)
            sessions.append(Session(platform, account_name, cookie_file))
        return sessions

    def list_sessions_by_platform(self, platform: str) -> List[Session]:
        """List sessions for a specific platform."""
        sessions = []
        if not self.cookies_dir.exists():
            return sessions

        for cookie_file in self.cookies_dir.glob(f"{platform}_*.json"):
            filename = cookie_file.stem
            if "_" not in filename:
                continue
            _, account_name = filename.split("_", 1)
            sessions.append(Session(platform, account_name, cookie_file))
        return sessions

    def delete_session(self, platform: str, account_name: str) -> bool:
        """Delete a session."""
        cookie_file = self.cookies_dir / f"{platform}_{account_name}.json"
        try:
            if cookie_file.exists():
                cookie_file.unlink()
                return True
        except Exception:
            pass
        return False
