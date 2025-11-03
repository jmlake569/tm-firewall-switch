## Trend Micro Cloud One Workload Security - Firewall Enabler

This utility enables the Firewall module for workloads managed by Trend Micro Cloud One Workload Security using a CSV list of hostnames.

### Prerequisites
- **Python**: 3.8+
- **Dependencies**: `requests`

Install dependencies:

```bash
python3 -m pip install --upgrade pip
python3 -m pip install requests
```

### Files
- `enable_firewall.py`: Main CLI tool
- `hostnames.example.csv`: Example CSV input (copy and edit for your environment)

### CSV Format
The tool accepts a simple CSV containing hostnames. A header row is optional; if present, it will be detected and skipped.

Example (`hostnames.example.csv`):

```csv
hostname
web-01
app-02

db-03.example.local
```

### Configuration
- **Base URL**: Defaults to `https://workload.us-1.cloudone.trendmicro.com`. Override via:
  - Env var: `C1_WS_API_URL`
  - CLI flag: `--url`
- **API Key**: Provide via either:
  - Env var: `C1_WS_API_KEY`
  - CLI flag: `--key`

### Quick Start Examples
- Using environment variables (recommended):
```bash
export C1_WS_API_KEY='YOUR_API_SECRET_KEY'
# optional if not us-1 region
# export C1_WS_API_URL='https://workload.eu-1.cloudone.trendmicro.com'

python3 enable_firewall.py hostnames.csv --dry-run
```

- Passing values explicitly (no env vars):
```bash
python3 enable_firewall.py hostnames.csv \
  --url https://workload.us-1.cloudone.trendmicro.com \
  --key 'YOUR_API_SECRET_KEY' \
  --dry-run
```

- Standard run (applies changes):
```bash
python3 enable_firewall.py hostnames.csv --key "$C1_WS_API_KEY"
```

- One-liner without exporting (doesn’t persist in shell):
```bash
C1_WS_API_KEY='YOUR_API_SECRET_KEY' python3 enable_firewall.py hostnames.csv --dry-run
```

- Secure prompt for the key (input hidden in zsh):
```bash
read -s "C1_WS_API_KEY?API key: "; echo
python3 enable_firewall.py hostnames.csv --dry-run
```

### Usage
Run the tool by providing the CSV file, API base URL, and API secret key. The base URL and key can also come from environment variables as described above.

```bash
python enable_firewall.py hostnames.csv --url https://workload.us-1.cloudone.trendmicro.com --key YOUR_API_SECRET_KEY
```

- **--url**: Cloud One Workload Security API base URL (defaults to `C1_WS_API_URL` or `https://workload.us-1.cloudone.trendmicro.com`)
- **--key**: API secret key (defaults to `C1_WS_API_KEY` if set)
- **--dry-run**: Print actions without making changes

#### Dry Run Example
```bash
python enable_firewall.py hostnames.csv \
  --url https://workload.us-1.cloudone.trendmicro.com \
  --key YOUR_API_SECRET_KEY \
  --dry-run
```

### Exit Codes and Output
The script prints a summary of successes, not found entries, and errors. Ensure hostnames match those shown in Workload Security exactly (case-insensitive match on `hostName`).

### Troubleshooting
- Verify your API key and base URL are correct.
- Ensure the listed hostnames exist in Workload Security and the account tied to the API key has permission to list/modify computers.
- Network egress to the Cloud One endpoint must be allowed.

### Security Notes
- Treat the API secret key as sensitive. Prefer passing it via secure means (e.g., environment variable expanded into the command, shell history disabled) and avoid committing it to source control.
