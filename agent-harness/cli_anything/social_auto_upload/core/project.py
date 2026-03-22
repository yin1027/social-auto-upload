"""
Core module for project management.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any


class Project:
    """Represents a social-auto-upload project."""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.cookies_dir = base_dir / "cookies"
        self.video_dir = base_dir / "videoFile"
        self.db_dir = base_dir / "db"
        self.config_file = base_dir / "conf.py"

    def get_account_file(self, platform: str, account_name: str) -> Path:
        """Get the cookie file path for an account."""
        return self.cookies_dir / f"{platform}_{account_name}.json"

    def list_accounts(self, platform: Optional[str] = None) -> List[Dict[str, str]]:
        """List all accounts, optionally filtered by platform."""
        accounts = []
        if not self.cookies_dir.exists():
            return accounts

        for cookie_file in self.cookies_dir.glob("*_*.json"):
            filename = cookie_file.stem
            if "_" not in filename:
                continue
            acc_platform, account_name = filename.split("_", 1)
            if platform and acc_platform != platform:
                continue
            accounts.append({
                "platform": acc_platform,
                "account": account_name,
                "cookie_file": str(cookie_file)
            })
        return accounts

    def get_account(self, platform: str, account_name: str) -> Optional[Dict[str, Any]]:
        """Get account details."""
        account_file = self.get_account_file(platform, account_name)
        if not account_file.exists():
            return None

        try:
            with open(account_file, "r", encoding="utf-8") as f:
                cookie_data = json.load(f)
            return {
                "platform": platform,
                "account": account_name,
                "cookie_file": str(account_file),
                "cookie_data": cookie_data
            }
        except Exception:
            return None

    def ensure_directories(self):
        """Ensure required directories exist."""
        self.cookies_dir.mkdir(exist_ok=True)
        self.video_dir.mkdir(exist_ok=True)
        self.db_dir.mkdir(exist_ok=True)

    def is_configured(self) -> bool:
        """Check if the project is configured."""
        return self.config_file.exists()

    def get_config(self) -> Dict[str, Any]:
        """Get configuration values."""
        if not self.config_file.exists():
            return {}

        # Read conf.py and extract variables
        config = {}
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                content = f.read()
                # Simple variable extraction
                for line in content.split("\n"):
                    line = line.strip()
                    if "=" in line and not line.startswith("#"):
                        key, value = line.split("=", 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if value:
                            config[key] = value
        except Exception:
            pass
        return config
