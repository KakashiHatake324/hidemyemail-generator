<p align="center"><img width=60% src="docs/header.png"></p>

> Automated generation of Apple's iCloud emails via HideMyEmail.

_You do need to have an active iCloud+ subscription to be able to generate iCloud emails..._

<p align="center"><img src="docs/example.png"></p>

# iCloud Hide My Email Generator

A Python tool to generate iCloud Hide My Email addresses using the official iCloud API.

## Features

- Generate iCloud Hide My Email addresses
- Reserve generated emails for forwarding
- List existing Hide My Email addresses
- Auto-run mode for continuous generation
- Rich console interface with progress indicators

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Setup

1. Create cookie files with your iCloud session cookies:
   - `rafael.txt` - First cookie file
   - `volatile.txt` - Second cookie file

2. Each cookie file should contain your iCloud session cookies (one per line)

## Usage

### Generate emails manually
```bash
python cli.py generate --count 5
```

### List existing emails
```bash
python cli.py list --active
```

### Auto-run mode (NEW!)
Run the generator automatically every 45 minutes for 5 emails per iteration:
```bash
python cli.py auto-run
```

Customize the auto-run parameters:
```bash
python cli.py auto-run --count 10 --interval 30
```

This will:
- Generate 10 emails per iteration
- Wait 30 minutes between iterations
- Process both `rafael.txt` and `volatile.txt` cookie files
- Save generated emails to timestamped files

### Direct execution
```bash
python main.py
```

## Auto-run Mode Details

The auto-run mode will:
1. Process each cookie file (`rafael.txt` and `volatile.txt`)
2. Generate the specified number of emails for each file
3. Save emails to timestamped files (e.g., `emails_rafael_20241201_143022.txt`)
4. Wait for the specified interval (default: 45 minutes)
5. Repeat the process indefinitely

You can interrupt the auto-run at any time with Ctrl+C.

## Files

- `main.py` - Main application logic
- `cli.py` - Command-line interface
- `icloud/hidemyemail.py` - iCloud API client
- `rafael.txt` - First cookie file
- `volatile.txt` - Second cookie file

## Output

Generated emails are saved to:
- `emails.txt` - For manual generation
- `emails_[cookiefile]_[timestamp].txt` - For auto-run mode

## Requirements

- Python 3.7+
- aiohttp
- rich
- click

## License

MIT License
