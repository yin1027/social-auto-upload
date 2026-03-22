# social-auto-upload CLI Harness

## Overview
- **Software**: social-auto-upload
- **Type**: Video automation publishing tool
- **Description**: Automated video upload to social media platforms (Douyin, Tencent, TikTok, Kuaishou, Bilibili, Xiaohongshu, Baijiahao)
- **Language**: Python
- **Repository**: https://github.com/dreammis/social-auto-upload

## Architecture

### Entry Points
1. **CLI**: `cli_main.py` - Command-line interface for video upload and login
2. **Backend**: `sau_backend.py` - Flask API server (port 5409)
3. **Web UI**: Vue.js frontend in `sau_frontend/` directory

### Supported Platforms
| Platform | CLI Support | Upload Type |
|----------|-------------|-------------|
| douyin   | Yes         | Playwright  |
| tencent  | Yes         | Playwright  |
| tiktok   | Yes         | Playwright  |
| kuaishou | Yes         | Playwright  |
| bilibili | No (direct) | Examples    |
| xiaohongshu | No (direct) | Examples |
| baijiahao | No (direct) | Examples  |

### CLI Actions
- `login` - Login to platform and save cookie
- `upload` - Upload video to platform
- `watch` - Watch uploaded video status

### Data Model
- **Database**: SQLite (`db/database.db`)
- **Tables**: `user_info`, `file_records`
- **Cookies**: JSON files in `cookies/` directory
- **Videos**: Stored in `videoFile/` directory

### Key Files
```
social-auto-upload/
├── cli_main.py           # CLI entry point
├── sau_backend.py        # Flask API backend
├── conf.example.py       # Configuration template
├── uploader/             # Platform-specific uploaders
│   ├── douyin_uploader/
│   ├── tencent_uploader/
│   ├── tk_uploader/      # TikTok
│   ├── ks_uploader/     # Kuaishou
│   ├── bilibili_uploader/
│   ├── xhs_uploader/    # Xiaohongshu
│   └── baijiahao_uploader/
├── myUtils/              # Utility modules
│   ├── auth.py          # Cookie authentication
│   ├── login.py         # Login handlers
│   └── postVideo.py     # Video posting logic
├── utils/               # Shared utilities
│   ├── base_social_media.py
│   ├── constant.py
│   └── files_times.py
├── db/                  # Database
│   └── createTable.py
└── examples/            # Usage examples
    ├── get_*_cookie.py
    └── upload_video_to_*.py
```

## CLI Usage

### Login
```bash
python cli_main.py <platform> <account_name> login
# Example: python cli_main.py douyin xiaoA login
```

### Upload Video
```bash
python cli_main.py <platform> <account_name> upload <video_file> [-pt 0|1] [-t "YYYY-MM-DD HH:MM"]
# Example: python cli_main.py douyin xiaoA upload videos/myvideo.mp4 -pt 0
# Example: python cli_main.py douyin xiaoA upload videos/myvideo.mp4 -pt 1 -t "2025-01-01 10:00"
```

## API Endpoints (Backend)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web UI index |
| `/upload` | POST | Upload video file |
| `/uploadSave` | POST | Upload and save to DB |
| `/getFiles` | GET | List all files |
| `/getAccounts` | GET | List all accounts |
| `/getValidAccounts` | GET | List valid accounts |
| `/deleteFile` | GET | Delete file |
| `/deleteAccount` | GET | Delete account |
| `/login` | GET | Start login (SSE) |
| `/postVideo` | POST | Post video to platform |
| `/postVideoBatch` | POST | Batch post videos |
| `/uploadCookie` | POST | Upload cookie file |
| `/downloadCookie` | GET | Download cookie file |

## Configuration

Required configuration in `conf.py` (copy from `conf.example.py`):
- `BASE_DIR`: Project root path
- `XHS_SERVER`: Xiaohongshu server URL (default: http://127.0.0.1:11901)
- `LOCAL_CHROME_PATH`: Path to Chrome browser
- `LOCAL_CHROME_HEADLESS`: Run Chrome headless mode

## Dependencies

- Python 3.10+
- Playwright (chromium, firefox)
- Flask + Flask-CORS
- SQLite3 (built-in)
- See `requirements.txt` for full list
