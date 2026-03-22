---
name: social-auto-upload
description: CLI harness for automated video upload to social media platforms
version: 0.1.0
platforms:
  - douyin
  - tencent
  - tiktok
  - kuaishou
  - bilibili
  - xiaohongshu
  - baijiahao
---

# social-auto-upload Skill

## Overview

This skill provides a CLI interface for automated video uploading to multiple social media platforms.

## Supported Actions

### Account Management
- List accounts: `cli-anything-social-auto-upload account list [--platform PLATFORM] [--json]`

### Login
- Start login: `cli-anything-social-auto-upload login start <platform> <account_name>`

### Upload
- Upload video: `cli-anything-social-auto-upload upload video <platform> <account_name> <video_file> [-pt 0|1] [-t "YYYY-MM-DD HH:MM"] [--title TITLE] [--tags TAGS] [--json]`

### Information
- List platforms: `cli-anything-social-auto-upload platforms`
- Platform info: `cli-anything-social-auto-upload info <platform>`
- System status: `cli-anything-social-auto-upload status`

## Agent Usage Examples

### Upload a video to Douyin
```
Action: cli-anything-social-auto-upload upload video douyin my_account /path/to/video.mp4
```

### List all accounts
```
Action: cli-anything-social-auto-upload account list --json
```

### Schedule a video for later
```
Action: cli-anything-social-auto-upload upload video douyin my_account video.mp4 --publish-type 1 --schedule "2025-01-01 10:00"
```

## Platform Mapping

| Platform | Cookie File | Upload Module |
|----------|-------------|---------------|
| douyin | cookies/douyin_{account}.json | uploader.douyin_uploader |
| tencent | cookies/tencent_{account}.json | uploader.tencent_uploader |
| tiktok | cookies/tiktok_{account}.json | uploader.tk_uploader |
| kuaishou | cookies/kuaishou_{account}.json | uploader.ks_uploader |

## Data Locations

- Base directory: Project root (where conf.py is located)
- Cookies: `{base_dir}/cookies/`
- Videos: `{base_dir}/videoFile/`
- Database: `{base_dir}/db/database.db`

## Configuration Required

- `conf.py` must exist with:
  - `LOCAL_CHROME_PATH`: Path to Chrome browser
  - `BASE_DIR`: Project root path

## Notes

- Upload requires valid cookie file for the account
- Scheduled publishing requires future datetime in format `YYYY-MM-DD HH:MM`
- Video title and tags can be specified via CLI or read from `.txt` file with same name as video
