# system_snapshot_tool

A small Python CLI tool to collect a basic system snapshot for troubleshooting and record-keeping.

## Features

- Collects common system information
- Saves each command output into a separate text file
- Creates a timestamped output directory under `runs/`
- Uses only Python standard library

## Collected commands

- `date`
- `hostname`
- `uname -a`
- `uptime`
- `df -h`
- `free -m`
- `ss -lntp`
- `systemctl --failed`
- `journalctl -p err -n 50`

## Requirements

- Python 3.9+
- Linux environment recommended

## Usage

```bash
python main.py
```

You can also specify another output base directory:

```bash
python main.py --output-dir output
```

## Example output

```text
runs/
└── snapshot_2026-04-06_10-30-00/
    ├── metadata.txt
    ├── date.txt
    ├── hostname.txt
    ├── uname.txt
    ├── uptime.txt
    ├── df_h.txt
    ├── free_m.txt
    ├── ss_lntp.txt
    ├── systemctl_failed.txt
    └── journalctl_err.txt
```

## Notes

Some commands may not be available depending on the environment.
In that case, the tool records the error message in the corresponding file.
