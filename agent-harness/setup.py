from setuptools import setup, find_namespace_packages

setup(
    name="cli-anything-social-auto-upload",
    version="0.1.0",
    description="CLI harness for social-auto-upload - Automated video upload to social media",
    author="social-auto-upload team",
    author_email="",
    url="https://github.com/dreammis/social-auto-upload",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    package_dir={
        "cli_anything": "cli_anything",
    },
    python_requires=">=3.10",
    install_requires=[
        "click>=8.0.0",
        "rich>=13.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "cli-anything-social-auto-upload=cli_anything.social_auto_upload.social_auto_upload_cli:cli",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
