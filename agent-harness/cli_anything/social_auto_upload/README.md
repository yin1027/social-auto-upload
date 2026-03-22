# social-auto-upload CLI

CLI harness for [social-auto-upload](https://github.com/dreammis/social-auto-upload) - Automated video upload to social media platforms.

## Features

- **Account Management**: List, manage login sessions for multiple platforms
- **Video Upload**: Upload videos to Douyin, Tencent, TikTok, Kuaishou
- **Scheduled Publishing**: Schedule video uploads for future times
- **Multiple Accounts**: Support multiple accounts per platform
- **JSON Output**: Machine-readable output for automation

## Installation

### From PyPI (coming soon)
```bash
pip install cli-anything-social-auto-upload
```

### From Source
```bash
cd agent-harness
pip install -e .
```

## Usage

### List Accounts
```bash
# List all accounts
cli-anything-social-auto-upload account list

# List accounts for specific platform
cli-anything-social-auto-upload account list --platform douyin

# JSON output
cli-anything-social-auto-upload account list --json
```

### Login
```bash
# Start login process
cli-anything-social-auto-upload login start <platform> <account_name>

# Example
cli-anything-social-auto-upload login start douyin my_account
```

### Upload Video
```bash
# Immediate upload
cli-anything-social-auto-upload upload video <platform> <account_name> <video_file>

# Example
cli-anything-social-auto-upload upload video douyin my_account videos/myvideo.mp4

# Scheduled upload
cli-anything-social-auto-upload upload video douyin my_account videos/myvideo.mp4 --publish-type 1 --schedule "2025-01-01 10:00"

# With custom title and tags
cli-anything-social-auto-upload upload video douyin my_account videos/myvideo.mp4 --title "My Video" --tags "tag1,tag2"

# JSON output
cli-anything-social-auto-upload upload video douyin my_account videos/myvideo.mp4 --json
```

### Platform Information
```bash
# List all supported platforms
cli-anything-social-auto-upload platforms

# Get info for specific platform
cli-anything-social-auto-upload info douyin
```

### System Status
```bash
# Check system status
cli-anything-social-auto-upload status
```

## Supported Platforms

| Platform | CLI Support | Description |
|----------|-------------|-------------|
| douyin   | Yes         | 抖音 - Chinese TikTok |
| tencent  | Yes         | 视频号 - Tencent Video |
| tiktok   | Yes         | TikTok - International |
| kuaishou | Yes         | 快手 - Kuaishou |
| bilibili | Via Examples | B站 - Bilibili |
| xiaohongshu | Via Examples | 小红书 - Xiaohongshu |
| baijiahao | Via Examples | 百家号 - Baijiahao |

## Configuration

The CLI uses the same configuration as the main social-auto-upload project:

1. Copy `conf.example.py` to `conf.py`
2. Configure `LOCAL_CHROME_PATH` to your Chrome browser
3. Ensure required directories exist:
   - `cookies/` - For account cookies
   - `videoFile/` - For video files
   - `db/` - For database

## Development

### Running Tests
```bash
# Unit tests
pytest test_core.py -v

# E2E tests (requires installation)
CLI_ANYTHING_FORCE_INSTALLED=1 pytest test_full_e2e.py -v

# All tests
pytest -v
```

## License

MIT License - See [LICENSE](LICENSE) for details.

## Credits

- [social-auto-upload](https://github.com/dreammis/social-auto-upload) - Main project
