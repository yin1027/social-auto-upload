"""
social-auto-upload CLI - Command-line interface for video automation publishing.

This CLI provides commands for:
- Login to social media platforms
- Upload videos to platforms
- Manage accounts and configurations
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

import click
from rich.console import Console
from rich.table import Table
from rich import print as rprint

# Determine the project root (parent of agent-harness)
# This allows imports to work from any directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent

# Add project root to sys.path for imports
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import uploader modules - these require the full package
try:
    from conf import BASE_DIR
    from uploader.douyin_uploader.main import douyin_setup, DouYinVideo
    from uploader.ks_uploader.main import ks_setup, KSVideo
    from uploader.tencent_uploader.main import weixin_setup, TencentVideo
    from uploader.tk_uploader.main_chrome import tiktok_setup, TiktokVideo
    from utils.base_social_media import get_supported_social_media, get_cli_action
    from utils.files_times import get_title_and_hashtags
    UPLOADER_AVAILABLE = True
except ImportError as e:
    # Fallback: use PROJECT_ROOT as BASE_DIR
    BASE_DIR = PROJECT_ROOT
    UPLOADER_AVAILABLE = False

    def get_supported_social_media():
        return ["douyin", "tencent", "tiktok", "kuaishou"]
    def get_cli_action():
        return ["upload", "login", "watch"]

    # Placeholder functions when uploader is not available
    async def douyin_setup(*args, **kwargs):
        raise RuntimeError("Uploader modules not available. Please ensure conf.py exists in project root.")
    async def tiktok_setup(*args, **kwargs):
        raise RuntimeError("Uploader modules not available. Please ensure conf.py exists in project root.")
    async def weixin_setup(*args, **kwargs):
        raise RuntimeError("Uploader modules not available. Please ensure conf.py exists in project root.")
    async def ks_setup(*args, **kwargs):
        raise RuntimeError("Uploader modules not available. Please ensure conf.py exists in project root.")

console = Console()

# Supported platforms
PLATFORMS = get_supported_social_media()
ACTIONS = get_cli_action()


def get_all_platforms() -> List[str]:
    """Get all available platforms including those without CLI support."""
    return ["douyin", "tencent", "tiktok", "kuaishou", "bilibili", "xiaohongshu", "baijiahao"]


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """social-auto-upload CLI - Automated video upload to social media platforms."""
    pass


@cli.group()
def account():
    """Manage accounts."""
    pass


@account.command("list")
@click.option("--platform", "-p", type=str, help="Filter by platform")
@click.option("--json", "json_output", is_flag=True, help="Output as JSON")
def list_accounts(platform: Optional[str], json_output: bool):
    """List all configured accounts."""
    accounts = []
    cookies_dir = Path(BASE_DIR / "cookies")

    if cookies_dir.exists():
        for cookie_file in cookies_dir.glob("*_*.json"):
            # Parse filename: platform_account.json
            filename = cookie_file.stem
            if "_" in filename:
                acc_platform, account_name = filename.split("_", 1)
                if platform and acc_platform != platform:
                    continue
                accounts.append({
                    "platform": acc_platform,
                    "account": account_name,
                    "cookie_file": str(cookie_file)
                })

    if json_output:
        console.print_json(json.dumps(accounts))
        return

    table = Table(title="Accounts")
    table.add_column("Platform", style="cyan")
    table.add_column("Account", style="green")
    table.add_column("Cookie File", style="dim")

    for acc in accounts:
        table.add_row(acc["platform"], acc["account"], acc["cookie_file"])

    console.print(table)


@cli.group()
def upload():
    """Upload videos to platforms."""
    pass


@upload.command("video")
@click.argument("platform", type=click.Choice(PLATFORMS))
@click.argument("account_name")
@click.argument("video_file", type=click.Path(exists=True))
@click.option("-pt", "--publish-type", type=click.Choice(["0", "1"]), default="0",
              help="0 for immediate, 1 for scheduled")
@click.option("-t", "--schedule", type=str,
              help="Schedule time in %Y-%m-%d %H:%M format")
@click.option("--title", type=str, help="Video title (overrides .txt file)")
@click.option("--tags", type=str, help="Tags (comma-separated)")
@click.option("--json", "json_output", is_flag=True, help="Output result as JSON")
def upload_video(
    platform: str,
    account_name: str,
    video_file: str,
    publish_type: str,
    schedule: Optional[str],
    title: Optional[str],
    tags: Optional[str],
    json_output: bool
):
    """Upload a video to the specified platform."""
    asyncio.run(_upload_video_async(
        platform, account_name, video_file, publish_type,
        schedule, title, tags, json_output
    ))


async def _upload_video_async(
    platform: str,
    account_name: str,
    video_file: str,
    publish_type: str,
    schedule: Optional[str],
    title: Optional[str],
    tags: Optional[str],
    json_output: bool
):
    """Async implementation of video upload."""
    account_file = Path(BASE_DIR / "cookies" / f"{platform}_{account_name}.json")
    account_file.parent.mkdir(exist_ok=True)

    if not account_file.exists():
        console.print(f"[red]Error: Account file not found: {account_file}[/red]")
        console.print(f"Run: cli-anything-social-auto-upload account login {platform} {account_name}")
        sys.exit(1)

    # Get title and tags from file or CLI
    if not title or not tags:
        file_title, file_tags = get_title_and_hashtags(video_file)
        title = title or file_title
        tags = tags or file_tags

    # Parse schedule
    publish_date = None
    if publish_type == "1":
        if not schedule:
            console.print("[red]Error: --schedule is required for scheduled publishing[/red]")
            sys.exit(1)
        try:
            publish_date = datetime.strptime(schedule, "%Y-%m-%d %H:%M")
        except ValueError:
            console.print("[red]Error: Invalid schedule format. Use %Y-%m-%d %H:%M[/red]")
            sys.exit(1)

    console.print(f"[cyan]Uploading to {platform} (account: {account_name})[/cyan]")

    try:
        if platform == "douyin":
            await douyin_setup(str(account_file), handle=False)
            app = DouYinVideo(title, video_file, tags, publish_date, account_file)
        elif platform == "tiktok":
            await tiktok_setup(account_file, handle=True)
            app = TiktokVideo(title, video_file, tags, publish_date, account_file)
        elif platform == "tencent":
            await weixin_setup(account_file, handle=True)
            from utils.constant import TencentZoneTypes
            category = TencentZoneTypes.LIFESTYLE.value
            app = TencentVideo(title, video_file, tags, publish_date, account_file, category)
        elif platform == "kuaishou":
            await ks_setup(account_file, handle=True)
            app = KSVideo(title, video_file, tags, publish_date, account_file)
        else:
            console.print(f"[red]Error: Unsupported platform: {platform}[/red]")
            sys.exit(1)

        await app.main()

        result = {
            "status": "success",
            "platform": platform,
            "account": account_name,
            "video": video_file,
            "title": title,
            "scheduled": publish_date is not None
        }

        if json_output:
            console.print_json(json.dumps(result))
        else:
            console.print("[green]Video uploaded successfully![/green]")

    except Exception as e:
        error_result = {
            "status": "error",
            "platform": platform,
            "account": account_name,
            "error": str(e)
        }
        if json_output:
            console.print_json(json.dumps(error_result))
        else:
            console.print(f"[red]Error uploading video: {e}[/red]")
        sys.exit(1)


@cli.group()
def login():
    """Login to platforms."""
    pass


@login.command("start")
@click.argument("platform", type=click.Choice(PLATFORMS))
@click.argument("account_name")
@click.option("--json", "json_output", is_flag=True, help="Output result as JSON")
def login_start(platform: str, account_name: str, json_output: bool):
    """Start login process for a platform account."""
    asyncio.run(_login_async(platform, account_name, json_output))


async def _login_async(platform: str, account_name: str, json_output: bool):
    """Async implementation of login."""
    account_file = Path(BASE_DIR / "cookies" / f"{platform}_{account_name}.json")
    account_file.parent.mkdir(exist_ok=True)

    console.print(f"[cyan]Starting login for {platform} (account: {account_name})[/cyan]")
    console.print("[yellow]Please scan the QR code in the opened browser window[/yellow]")

    try:
        if platform == "douyin":
            await douyin_setup(str(account_file), handle=True)
        elif platform == "tiktok":
            await tiktok_setup(account_file, handle=True)
        elif platform == "tencent":
            await weixin_setup(account_file, handle=True)
        elif platform == "kuaishou":
            await ks_setup(account_file, handle=True)
        else:
            console.print(f"[red]Error: Unsupported platform: {platform}[/red]")
            sys.exit(1)

        result = {
            "status": "success",
            "platform": platform,
            "account": account_name,
            "cookie_file": str(account_file)
        }

        if json_output:
            console.print_json(json.dumps(result))
        else:
            console.print(f"[green]Login successful! Cookie saved to {account_file}[/green]")

    except Exception as e:
        error_result = {
            "status": "error",
            "platform": platform,
            "account": account_name,
            "error": str(e)
        }
        if json_output:
            console.print_json(json.dumps(error_result))
        else:
            console.print(f"[red]Error during login: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("platform", type=click.Choice(PLATFORMS))
def info(platform: str):
    """Show platform information."""
    platform_info = {
        "douyin": "抖音 - Chinese TikTok",
        "tencent": "视频号 - Tencent Video Channel",
        "tiktok": "TikTok - International",
        "kuaishou": "快手 - Kuaishou"
    }

    console.print(f"[cyan]{platform}:[/cyan] {platform_info.get(platform, 'Unknown')}")
    console.print(f"Cookie path: {BASE_DIR / 'cookies' / f'{platform}_<account_name>.json'}")


@cli.command()
def platforms():
    """List all supported platforms."""
    table = Table(title="Supported Platforms")
    table.add_column("Platform", style="cyan")
    table.add_column("CLI Support", style="green")
    table.add_column("Description", style="dim")

    all_platforms = [
        ("douyin", "Yes", "抖音 - Chinese TikTok"),
        ("tencent", "Yes", "视频号 - Tencent Video Channel"),
        ("tiktok", "Yes", "TikTok - International"),
        ("kuaishou", "Yes", "快手 - Kuaishou"),
        ("bilibili", "No", "B站 - Bilibili (via examples)"),
        ("xiaohongshu", "No", "小红书 - Xiaohongshu (via examples)"),
        ("baijiahao", "No", "百家号 - Baijiahao (via examples)"),
    ]

    for p in all_platforms:
        table.add_row(*p)

    console.print(table)


@cli.command()
@click.option("--json", "json_output", is_flag=True, help="Output as JSON")
def status(json_output: bool):
    """Show system status."""
    status_info = {
        "base_dir": str(BASE_DIR),
        "cookies_dir": str(BASE_DIR / "cookies"),
        "video_dir": str(BASE_DIR / "videoFile"),
        "db_path": str(BASE_DIR / "db" / "database.db"),
    }

    # Check directories
    for key, path in status_info.items():
        if "dir" in key or "path" in key:
            p = Path(path)
            status_info[key] = {
                "path": str(p),
                "exists": p.exists()
            }

    if json_output:
        console.print_json(json.dumps(status_info))
    else:
        console.print("[cyan]System Status:[/cyan]")
        console.print(f"Base Directory: {BASE_DIR}")
        console.print(f"Cookies Directory: {(BASE_DIR / 'cookies').exists()}")
        console.print(f"Video Directory: {(BASE_DIR / 'videoFile').exists()}")
        console.print(f"Database: {(BASE_DIR / 'db' / 'database.db').exists()}")


if __name__ == "__main__":
    cli()
