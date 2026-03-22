"""
Core module for video upload operations.
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any


class UploadTask:
    """Represents a video upload task."""

    def __init__(
        self,
        platform: str,
        account_name: str,
        video_file: Path,
        title: Optional[str] = None,
        tags: Optional[List[str]] = None,
        scheduled_time: Optional[datetime] = None,
        is_draft: bool = False
    ):
        self.platform = platform
        self.account_name = account_name
        self.video_file = video_file
        self.title = title
        self.tags = tags or []
        self.scheduled_time = scheduled_time
        self.is_draft = is_draft
        self.status = "pending"
        self.created_at = datetime.now()
        self.completed_at = None
        self.error = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary."""
        return {
            "platform": self.platform,
            "account_name": self.account_name,
            "video_file": str(self.video_file),
            "title": self.title,
            "tags": self.tags,
            "scheduled_time": self.scheduled_time.isoformat() if self.scheduled_time else None,
            "is_draft": self.is_draft,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "error": self.error
        }

    def __repr__(self):
        return f"UploadTask(platform={self.platform}, account={self.account_name}, status={self.status})"


class UploadManager:
    """Manages video upload tasks."""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.video_dir = base_dir / "videoFile"
        self.cookies_dir = base_dir / "cookies"

    def create_task(
        self,
        platform: str,
        account_name: str,
        video_file: str,
        title: Optional[str] = None,
        tags: Optional[List[str]] = None,
        scheduled_time: Optional[datetime] = None,
        is_draft: bool = False
    ) -> UploadTask:
        """Create a new upload task."""
        video_path = Path(video_file)
        if not video_path.is_absolute():
            video_path = self.video_dir / video_file

        return UploadTask(
            platform=platform,
            account_name=account_name,
            video_file=video_path,
            title=title,
            tags=tags,
            scheduled_time=scheduled_time,
            is_draft=is_draft
        )

    def validate_task(self, task: UploadTask) -> List[str]:
        """Validate a task and return list of errors."""
        errors = []

        # Check video file exists
        if not task.video_file.exists():
            errors.append(f"Video file not found: {task.video_file}")

        # Check cookie file exists
        cookie_file = self.cookies_dir / f"{task.platform}_{task.account_name}.json"
        if not cookie_file.exists():
            errors.append(f"Account cookie not found: {cookie_file}")

        # Validate scheduled time
        if task.scheduled_time and task.scheduled_time < datetime.now():
            errors.append("Scheduled time is in the past")

        return errors

    def get_supported_platforms(self) -> List[str]:
        """Get list of supported platforms."""
        return ["douyin", "tencent", "tiktok", "kuaishou"]

    def get_video_files(self) -> List[Path]:
        """Get list of video files."""
        if not self.video_dir.exists():
            return []
        return list(self.video_dir.glob("*.mp4"))
