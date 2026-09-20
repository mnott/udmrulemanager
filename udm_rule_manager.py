#!/usr/bin/env python3
# encoding: utf-8
r"""

UDM Pro Rule Manager

A command-line tool for managing UniFi Dream Machine Pro app blocking rules.

## Overview

This tool allows you to manage app blocking rules on your UDM Pro, including:
- Listing all blocking rules
- Enabling/disabling specific rules
- Checking rule status
- Managing rules by name
- Home Assistant integration support

## Requirements

### System Requirements
- Python 3.7+
- SSH access to your UDM Pro
- SSH key authentication configured

### Python Dependencies
```bash
# Option 1: Using pip (recommended)
pip install typer rich

# Option 2: For Home Assistant (if running as root in container)
pip install typer rich --root-user-action=ignore

# Option 3: Using Ubuntu/Debian packages
apt update && apt install python3-typer python3-rich

# Option 4: For Alpine Linux (Home Assistant OS)
apk add py3-pip && pip install typer rich --root-user-action=ignore
```

## Installation & Setup

### 1. Download the Script
```bash
wget https://raw.githubusercontent.com/mnott/udmrulemanager/refs/heads/master/udm_rule_manager.py
chmod +x udm_rule_manager.py
```

### 2. SSH Key Setup
Configure SSH key authentication to your UDM Pro:

```bash
# Generate SSH key if you don't have one
ssh-keygen -t rsa -b 4096 -C "your-email@example.com"

# Copy public key to UDM Pro (you'll need the password)
ssh-copy-id root@192.168.1.1

# Test SSH access
ssh root@192.168.1.1 "echo 'SSH setup successful'"
```

### 3. Find Your Rule Information
First, list all available rules to find the ones you want to manage:

```bash
./udm_rule_manager.py list -v
```

Note the Rule ID from the output - you'll need this for configuration.

## Configuration

### Environment Variables
Set these environment variables to customize the tool:

```bash
export UDM_HOST="192.168.1.1"              # Your UDM Pro IP address
export UDM_SSH_KEY="/config/.ssh/udm_id_rsa"  # optional identity file
export DEFAULT_RULE_NAME="Block Mangas"     # Default rule to manage
export DNS_BLOCK_RULE_NAME="Block Mangas"   # Rule coupled to the DNS blocklist flag
```

### Configuration File (Optional)
Create a `.env` file in the same directory:

```bash
# .env file
UDM_HOST=192.168.1.1
DEFAULT_RULE_NAME=Block Mangas
```

## Commands

### Basic Usage
```bash
# List all rules
./udm_rule_manager.py list

# List with detailed information (shows Rule IDs)
./udm_rule_manager.py list --verbose

# Enable the default rule
./udm_rule_manager.py enable

# Disable the default rule
./udm_rule_manager.py disable

# Check status of default rule
./udm_rule_manager.py status

# Toggle default rule between enabled/disabled
./udm_rule_manager.py toggle
```

### Advanced Usage
```bash
# Work with specific rules by name
./udm_rule_manager.py enable --rule "Block Social Media"
./udm_rule_manager.py disable --rule "Block Gaming"
./udm_rule_manager.py status --rule "Block Streaming"
./udm_rule_manager.py toggle --rule "Block Shopping"

# Short form options
./udm_rule_manager.py enable -r "My Rule"
./udm_rule_manager.py status -r "My Rule"
```

## Home Assistant Integration

### Prerequisites
- Home Assistant with SSH access to UDM Pro
- This script installed and working on your Home Assistant system

### Step 1: Install Script on Home Assistant
Copy `udm_rule_manager.py` to your Home Assistant `/config` directory.

### Step 2: Configure Shell Commands
Add to `/config/configuration.yaml`:

The container's `/root/.ssh` does not persist across restarts, so the SSH key must live under
`/config` and be passed via `UDM_SSH_KEY` on every invocation.

```yaml
# Shell commands for UDM Pro rule management
shell_command:
  udm_rule_enable: "UDM_SSH_KEY=/config/.ssh/udm_id_rsa python3 /config/udm_rule_manager.py enable"
  udm_rule_disable: "UDM_SSH_KEY=/config/.ssh/udm_id_rsa python3 /config/udm_rule_manager.py disable"
  udm_rule_toggle: "UDM_SSH_KEY=/config/.ssh/udm_id_rsa python3 /config/udm_rule_manager.py toggle"
  udm_rule_status: "UDM_SSH_KEY=/config/.ssh/udm_id_rsa python3 /config/udm_rule_manager.py status"
```

### Step 3: Create Input Boolean
Add to `/config/configuration.yaml`:

```yaml
# Input boolean for rule state
input_boolean:
  udm_rule_blocking:
    name: "UDM Pro App Blocking"
    icon: mdi:shield-check
```

### Step 4: Create Automations
Add to `/config/automations.yaml`:

```yaml
# Enable UDM Pro rule when input boolean is turned on
- id: udm_rule_enable_automation
  alias: "UDM Rule - Enable"
  trigger:
    - platform: state
      entity_id: input_boolean.udm_rule_blocking
      to: 'on'
  action:
    - service: shell_command.udm_rule_enable

# Disable UDM Pro rule when input boolean is turned off
- id: udm_rule_disable_automation
  alias: "UDM Rule - Disable"
  trigger:
    - platform: state
      entity_id: input_boolean.udm_rule_blocking
      to: 'off'
  action:
    - service: shell_command.udm_rule_disable
```

### Step 5: Create Dashboard Card
Add this card to your dashboard:

```yaml
type: entities
title: UDM Pro App Blocking
entities:
  - entity: input_boolean.udm_rule_blocking
    name: Block Apps
    icon: mdi:shield-check
show_header_toggle: false
```

### Advanced Dashboard (Button Cards)
For more advanced control, create button cards:

```yaml
type: horizontal-stack
cards:
  - type: button
    entity: input_boolean.udm_rule_blocking
    name: "Enable Blocking"
    icon: mdi:shield-plus
    tap_action:
      action: call-service
      service: shell_command.udm_rule_enable
    hold_action:
      action: more-info
  - type: button
    entity: input_boolean.udm_rule_blocking
    name: "Disable Blocking"
    icon: mdi:shield-off
    tap_action:
      action: call-service
      service: shell_command.udm_rule_disable
    hold_action:
      action: more-info
```

## Troubleshooting

### SSH Connection Issues
```bash
# Test SSH connection manually
ssh -v root@192.168.1.1

# Check SSH key is loaded
ssh-add -l

# Re-add SSH key if needed
ssh-add ~/.ssh/id_rsa
```

### Permission Issues
```bash
# Make script executable
chmod +x udm_rule_manager.py

# Check Python path in Home Assistant
which python3
```

### Rule Not Found
```bash
# List all available rules with IDs
./udm_rule_manager.py list --verbose

# Update your DEFAULT_RULE_NAME with the correct rule name
export DEFAULT_RULE_NAME="Block Mangas"
```

### MongoDB Connection Issues
- Ensure UDM Pro is accessible on the network
- Verify SSH key authentication is working
- Check if UDM Pro firmware supports MongoDB access

## Technical Details

### How It Works
1. **SSH Connection**: Connects to UDM Pro via SSH using key authentication
2. **MongoDB Access**: Uses the built-in MongoDB instance on port 27117
3. **Rule Management**: Modifies documents in the `ace.simple_app_block` collection
4. **State Management**:
   - `ALWAYS` mode = Rule enabled (blocking active)
   - `ONE_TIME_ONLY` with future date = Rule disabled (blocking inactive)

### Rule States
- **ALWAYS**: Rule is active and blocking traffic
- **ONE_TIME_ONLY**: Rule runs once at specified time (we set it to 2036 = effectively disabled)
- **NEVER**: Rule is completely disabled (may disappear from UI)
- **DAILY/WEEKLY**: Scheduled rules (not used by this tool)

### Security Notes
- Uses SSH key authentication (more secure than passwords)
- Connects directly to UDM Pro MongoDB (requires root access)
- No credentials stored in the script
- All communications encrypted via SSH

## DNS Blocklist Coupling

A self-healing script (`/mnt/data/dns-pin/apply-dns-pin.sh`) on the UDM Pro maintains dnsmasq
overrides and applies a LAN-wide DNS blocklist (`/mnt/data/dns-pin/blocklist.txt`) only while the
flag file `/mnt/data/dns-pin/blocklist.enabled` exists. A systemd timer re-runs the script every
10 seconds, so the flag is picked up on its own within that window; `enable`/`disable` also run
the apply script immediately over SSH for an instant switch.

The rule named by `DNS_BLOCK_RULE_NAME` (defaults to the same value as `DEFAULT_RULE_NAME`,
"Block Mangas") is coupled to this flag: enabling that rule touches the flag, disabling it removes
the flag, and both run the apply script. This sync also runs when the rule is already in the
requested state, so the DNS side cannot drift from the rule. Other rules are not affected.
Relevant environment variables:

```bash
export DNS_BLOCK_RULE_NAME="Block Mangas"   # Rule coupled to the DNS blocklist flag
export DNS_PIN_DIR="/mnt/data/dns-pin"      # Directory holding the flag file and apply script
```

## Support

### Getting Help
```bash
# General help
./udm_rule_manager.py --help

# Command-specific help
./udm_rule_manager.py list --help
./udm_rule_manager.py enable --help
```

### Common Use Cases

**Scheduled App Blocking**: Use Home Assistant automations to enable/disable rules based on time of day.

**Parental Controls**: Create dashboard cards for easy enabling/disabling of content filtering.

**Gaming Hours**: Toggle gaming-related blocking rules during specific hours.

**Work Hours**: Enable social media blocking during work hours automatically.

"""

#
# Imports
#
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
import subprocess
import json
import re

from rich import print
from rich import traceback
from rich import pretty
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import typer

pretty.install()
traceback.install()
console = Console()

app = typer.Typer(
    add_completion=False,
    rich_markup_mode="rich",
    no_args_is_help=True,
    help="UDM Pro Rule Manager - Manage app blocking rules on UniFi Dream Machine Pro",
    epilog="To get help about a specific command, use: udm_rule_manager.py COMMAND --help"
)

#
# Configuration
#
import os
UDM_HOST = os.getenv("UDM_HOST", "192.168.1.1")
UDM_SSH_KEY = os.getenv("UDM_SSH_KEY")
DEFAULT_RULE_NAME = os.getenv("DEFAULT_RULE_NAME", "Block Mangas")
# DEFAULT_RULE_ID removed - we use rule names now
DNS_BLOCK_RULE_NAME = os.getenv("DNS_BLOCK_RULE_NAME", "Block Mangas")
DNS_PIN_DIR = os.getenv("DNS_PIN_DIR", "/mnt/data/dns-pin")
DNS_BLOCK_FLAG = f"{DNS_PIN_DIR}/blocklist.enabled"
DNS_PIN_APPLY = f"{DNS_PIN_DIR}/apply-dns-pin.sh"

class RuleMode(str, Enum):
    """Rule scheduling modes"""
    ALWAYS = "ALWAYS"
    ONE_TIME_ONLY = "ONE_TIME_ONLY"
    NEVER = "NEVER"
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"

#
# MongoDB Helper Functions
#
def ssh_base_args() -> List[str]:
    """Build the common SSH argument list, adding an identity file if UDM_SSH_KEY is set"""
    if UDM_SSH_KEY and not os.path.isfile(UDM_SSH_KEY):
        console.print(f"[red]SSH identity file not found:[/red] {UDM_SSH_KEY}")
        raise typer.Exit(1)

    args = [
        "ssh",
        "-o", "LogLevel=ERROR",
        "-o", "ForwardX11=no",
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
    ]
    if UDM_SSH_KEY:
        args += ["-i", UDM_SSH_KEY, "-o", "IdentitiesOnly=yes"]
    args.append(f"root@{UDM_HOST}")
    return args

def execute_mongo_command(command: str) -> str:
    """Execute a MongoDB command on the UDM Pro"""
    # Build the SSH command (without --eval, we'll pipe the command via stdin)
    ssh_cmd = ssh_base_args() + ["/usr/bin/mongo --port 27117 --quiet"]

    try:
        # Execute with the command as stdin input
        result = subprocess.run(ssh_cmd, input=command, capture_output=True, text=True, timeout=10)
        if result.returncode != 0:
            # Filter out X11 warning from stderr if it still appears
            error_msg = result.stderr
            if "X11 forwarding request failed" in error_msg:
                lines = error_msg.split('\n')
                error_msg = '\n'.join([l for l in lines if "X11 forwarding" not in l])
            if error_msg.strip():
                console.print(f"[red]Error executing MongoDB command:[/red] {error_msg}")
            raise typer.Exit(1)
        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        console.print("[red]Timeout connecting to UDM Pro[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]SSH connection failed:[/red] {e}")
        raise typer.Exit(1)

def execute_ssh_command(command: str, timeout: int = 20) -> subprocess.CompletedProcess:
    """Execute an arbitrary shell command on the UDM Pro via SSH"""
    ssh_cmd = ssh_base_args() + [command]
    try:
        return subprocess.run(ssh_cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        return subprocess.CompletedProcess(ssh_cmd, returncode=1, stdout="", stderr=str(e))
    except Exception as e:
        return subprocess.CompletedProcess(ssh_cmd, returncode=1, stdout="", stderr=str(e))

def get_dns_blocklist_status() -> Optional[bool]:
    """Check whether the DNS blocklist flag file exists on the UDM Pro"""
    result = execute_ssh_command(f"test -f {DNS_BLOCK_FLAG}")
    if result.returncode not in (0, 1):
        return None
    return result.returncode == 0

def set_dns_blocklist(enabled: bool) -> bool:
    """Enable or disable the DNS blocklist by touching/removing the flag file and re-applying"""
    if enabled:
        cmd = f"touch {DNS_BLOCK_FLAG} && {DNS_PIN_APPLY}"
    else:
        cmd = f"rm -f {DNS_BLOCK_FLAG} && {DNS_PIN_APPLY}"

    result = execute_ssh_command(cmd)
    if result.returncode == 0:
        console.print(f"[green]DNS blocklist {'enabled' if enabled else 'disabled'}[/green]")
        return True
    else:
        console.print(f"[red]Failed to {'enable' if enabled else 'disable'} DNS blocklist:[/red] {result.stderr.strip()}")
        return False

def sync_dns_blocklist(rule: str, enabled: bool) -> None:
    """Keep the DNS blocklist in sync with the coupled app-block rule"""
    if rule != DNS_BLOCK_RULE_NAME:
        return
    set_dns_blocklist(enabled)

def get_all_rules() -> List[Dict[str, Any]]:
    """Get all app blocking rules from the UDM Pro"""
    js_template = """
    db = db.getSiblingDB('ace');
    var rules = [];
    db.simple_app_block.find({}).forEach(function(rule) {
        rules.push({
            id: rule._id.toString(),
            name: rule.name,
            mode: rule.schedule ? rule.schedule.mode : 'UNKNOWN',
            enabled: rule.enabled !== false
        });
    });
    print(JSON.stringify(rules));
    """
    js_code = js_template.strip()

    result = execute_mongo_command(js_code)
    # Remove the first line which is the database name "ace"
    lines = result.split('\n')
    if lines and lines[0] == 'ace':
        result = '\n'.join(lines[1:])
    try:
        # Extract JSON from the output (handle any extra output)
        json_match = re.search(r'\[.*\]', result, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return []
    except json.JSONDecodeError:
        console.print(f"[yellow]Warning: Could not parse rules output[/yellow]")
        return []

def find_rule_by_name(rule_name: str) -> Optional[str]:
    """Find a rule ID by its name"""
    js_template = """
    db = db.getSiblingDB('ace');
    var rule = db.simple_app_block.findOne({{'name': '{rule_name}'}});
    if (rule) {{
        print(rule._id.str);
    }} else {{
        print('NOT_FOUND');
    }}
    """
    # Escape single quotes in rule name for JavaScript
    escaped_name = rule_name.replace("'", "\\\\'")
    js_code = js_template.format(rule_name=escaped_name).strip()

    result = execute_mongo_command(js_code)
    # Remove the first line which is the database name "ace"
    lines = result.split('\n')
    if lines and lines[0] == 'ace':
        result = '\n'.join(lines[1:])
    if result and result != "NOT_FOUND":
        return result.strip()
    return None

def get_rule_status(rule_id: str) -> Dict[str, Any]:
    """Get detailed status of a specific rule"""
    js_template = """
    db = db.getSiblingDB('ace');
    var rule = db.simple_app_block.findOne({{'_id': ObjectId('{rule_id}')}});
    if (rule) {{
        var status = {{
            name: rule.name,
            mode: rule.schedule ? rule.schedule.mode : 'UNKNOWN',
            enabled: rule.enabled !== false
        }};
        if (rule.schedule && rule.schedule.date) {{
            status.scheduled_date = rule.schedule.date.toISOString();
        }}
        print(JSON.stringify(status));
    }} else {{
        print('NOT_FOUND');
    }}
    """
    js_code = js_template.format(rule_id=rule_id).strip()

    result = execute_mongo_command(js_code)
    # Remove the first line which is the database name "ace"
    lines = result.split('\n')
    if lines and lines[0] == 'ace':
        result = '\n'.join(lines[1:])
    if result and result != "NOT_FOUND":
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"error": "Could not parse status"}
    return {"error": "Rule not found"}

def update_rule_mode(rule_id: str, mode: RuleMode) -> bool:
    """Update the mode of a rule"""
    if mode == RuleMode.ALWAYS:
        js_template = """
        db = db.getSiblingDB('ace');
        var result = db.simple_app_block.updateOne(
            {{_id: ObjectId('{rule_id}')}},
            {{$set: {{schedule: {{
                mode: 'ALWAYS',
                repeat_on_days: [],
                all_day: false
            }}}}}}
        );
        print(result.modifiedCount);
        """
    elif mode == RuleMode.ONE_TIME_ONLY:
        js_template = """
        db = db.getSiblingDB('ace');
        var result = db.simple_app_block.updateOne(
            {{_id: ObjectId('{rule_id}')}},
            {{$set: {{schedule: {{
                mode: 'ONE_TIME_ONLY',
                repeat_on_days: [],
                all_day: false,
                time_range_start: '09:00',
                time_range_end: '12:00',
                date: ISODate('2036-08-22T22:00:00Z')
            }}}}}}
        );
        print(result.modifiedCount);
        """
    else:
        return False

    js_code = js_template.format(rule_id=rule_id).strip()

    result = execute_mongo_command(js_code)
    # Remove the first line which is the database name "ace"
    lines = result.split('\n')
    if lines and lines[0] == 'ace':
        result = '\n'.join(lines[1:])
    return result.strip() == "1"

#
# Command: List
#
@app.command()
def list(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed information")
) -> None:
    """
    List all app blocking rules on the UDM Pro.
    """
    rules = get_all_rules()

    if not rules:
        console.print("[yellow]No app blocking rules found[/yellow]")
        return

    table = Table(title="UDM Pro App Blocking Rules", show_header=True, header_style="bold magenta")
    table.add_column("Name", style="cyan", no_wrap=False)
    table.add_column("Mode", style="yellow")
    table.add_column("Status", style="green")

    if verbose:
        table.add_column("Rule ID", style="dim")

    for rule in rules:
        mode = rule.get('mode', 'UNKNOWN')
        status = "✅ Active" if mode == "ALWAYS" else "❌ Inactive"

        if verbose:
            table.add_row(
                rule['name'],
                mode,
                status,
                rule['id']
            )
        else:
            table.add_row(
                rule['name'],
                mode,
                status
            )

    console.print(table)

#
# Command: Enable
#
@app.command()
def enable(
    rule: Optional[str] = typer.Option(DEFAULT_RULE_NAME, "--rule", "-r", help="Rule name to enable")
) -> None:
    """
    Enable an app blocking rule (set to ALWAYS mode).
    """
    # Find rule ID
    rule_id = find_rule_by_name(rule)
    if not rule_id:
        console.print(f"[red]Rule '{rule}' not found![/red]")
        console.print("\n[yellow]Available rules:[/yellow]")
        list(verbose=False)
        raise typer.Exit(1)

    # Check current status first
    with console.status(f"[bold blue]Checking current status..."):
        current_status = get_rule_status(rule_id)

    if current_status.get('mode') == 'ALWAYS':
        console.print(f"[yellow]ℹ️  '{rule}' is already enabled[/yellow]")
        sync_dns_blocklist(rule, True)
        return

    # Update rule
    with console.status(f"[bold green]Enabling rule '{rule}'..."):
        success = update_rule_mode(rule_id, RuleMode.ALWAYS)

    if success:
        console.print(f"[green]✅ Successfully enabled '{rule}'[/green]")
        sync_dns_blocklist(rule, True)
    else:
        console.print(f"[red]❌ Failed to enable '{rule}'[/red]")
        raise typer.Exit(1)

#
# Command: Disable
#
@app.command()
def disable(
    rule: Optional[str] = typer.Option(DEFAULT_RULE_NAME, "--rule", "-r", help="Rule name to disable")
) -> None:
    """
    Disable an app blocking rule (set to ONE_TIME_ONLY in 2036).
    """
    # Find rule ID
    rule_id = find_rule_by_name(rule)
    if not rule_id:
        console.print(f"[red]Rule '{rule}' not found![/red]")
        console.print("\n[yellow]Available rules:[/yellow]")
        list(verbose=False)
        raise typer.Exit(1)

    # Check current status first
    with console.status(f"[bold blue]Checking current status..."):
        current_status = get_rule_status(rule_id)

    current_mode = current_status.get('mode')
    if current_mode != 'ALWAYS':
        console.print(f"[yellow]ℹ️  '{rule}' is already disabled (mode: {current_mode})[/yellow]")
        sync_dns_blocklist(rule, False)
        return

    # Update rule
    with console.status(f"[bold yellow]Disabling rule '{rule}'..."):
        success = update_rule_mode(rule_id, RuleMode.ONE_TIME_ONLY)

    if success:
        console.print(f"[green]✅ Successfully disabled '{rule}'[/green]")
        console.print("[dim]Rule scheduled for 2036 (effectively disabled)[/dim]")
        sync_dns_blocklist(rule, False)
    else:
        console.print(f"[red]❌ Failed to disable '{rule}'[/red]")
        raise typer.Exit(1)

#
# Command: Status
#
@app.command()
def status(
    rule: Optional[str] = typer.Option(DEFAULT_RULE_NAME, "--rule", "-r", help="Rule name to check")
) -> None:
    """
    Show the status of a specific app blocking rule.
    """
    # Find rule ID
    rule_id = find_rule_by_name(rule)
    if not rule_id:
        console.print(f"[red]Rule '{rule}' not found![/red]")
        console.print("\n[yellow]Available rules:[/yellow]")
        list(verbose=False)
        raise typer.Exit(1)

    # Get status
    with console.status(f"[bold blue]Checking status of '{rule}'..."):
        status_info = get_rule_status(rule_id)

    if "error" in status_info:
        console.print(f"[red]Error: {status_info['error']}[/red]")
        raise typer.Exit(1)

    # Display status in a nice panel
    mode = status_info.get('mode', 'UNKNOWN')
    is_active = mode == "ALWAYS"

    status_text = f"""
[bold]Rule Name:[/bold] {status_info.get('name', rule)}
[bold]Mode:[/bold] {mode}
[bold]Status:[/bold] {'✅ Active (Blocking)' if is_active else '❌ Inactive (Not Blocking)'}
"""

    if 'scheduled_date' in status_info:
        scheduled = datetime.fromisoformat(status_info['scheduled_date'].replace('Z', '+00:00'))
        status_text += f"[bold]Scheduled:[/bold] {scheduled.strftime('%Y-%m-%d %H:%M')}\n"

    if rule == DNS_BLOCK_RULE_NAME:
        with console.status(f"[bold blue]Checking DNS blocklist..."):
            dns_active = get_dns_blocklist_status()
        if dns_active is None:
            status_text += "[bold]DNS blocklist:[/bold] [red]⚠️  Unknown (SSH failed)[/red]\n"
        else:
            status_text += f"[bold]DNS blocklist:[/bold] {'✅ Active' if dns_active else '❌ Off'}\n"

    panel = Panel(
        status_text.strip(),
        title=f"[bold blue]Rule Status[/bold blue]",
        border_style="blue"
    )
    console.print(panel)

#
# Command: Toggle
#
@app.command()
def toggle(
    rule: Optional[str] = typer.Option(DEFAULT_RULE_NAME, "--rule", "-r", help="Rule name to toggle")
) -> None:
    """
    Toggle an app blocking rule between enabled and disabled states.
    """
    # Find rule ID
    rule_id = find_rule_by_name(rule)
    if not rule_id:
        console.print(f"[red]Rule '{rule}' not found![/red]")
        console.print("\n[yellow]Available rules:[/yellow]")
        list(verbose=False)
        raise typer.Exit(1)

    # Get current status
    with console.status(f"[bold blue]Checking current status..."):
        status_info = get_rule_status(rule_id)

    if "error" in status_info:
        console.print(f"[red]Error: {status_info['error']}[/red]")
        raise typer.Exit(1)

    current_mode = status_info.get('mode', 'UNKNOWN')

    # Toggle based on current state
    if current_mode == "ALWAYS":
        console.print(f"[yellow]Current state: ENABLED - Switching to DISABLED[/yellow]")
        disable(rule=rule)
    else:
        console.print(f"[cyan]Current state: DISABLED - Switching to ENABLED[/cyan]")
        enable(rule=rule)

#
# Command: Doc
#
@app.command()
def doc(
    title: str = typer.Option(None, help="The title of the document"),
    toc: bool = typer.Option(False, help="Whether to create a table of contents")
) -> None:
    """
    Generate documentation for this script.
    """
    import importlib
    import importlib.util
    import sys
    import os

    try:
        import doc2md
    except ImportError:
        console.print("[yellow]doc2md not installed. Install with: pip install doc2md[/yellow]")
        return

    def import_path(path):
        module_name = os.path.basename(path).replace("-", "_")
        spec = importlib.util.spec_from_loader(
            module_name,
            importlib.machinery.SourceFileLoader(module_name, path),
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sys.modules[module_name] = module
        return module

    mod_name = os.path.basename(__file__)
    if mod_name.endswith(".py"):
        mod_name = mod_name.rsplit(".py", 1)[0]
    atitle = title or mod_name.replace("_", "-")
    module = import_path(__file__)
    docstr = module.__doc__
    result = doc2md.doc2md(docstr, atitle, toc=toc, min_level=0)
    print(result)

#
# Main function
#
if __name__ == "__main__":
    try:
        app()
    except SystemExit as e:
        if e.code != 0:
            raise