# udm-rule-manager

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
export DEFAULT_RULE_NAME="Block Mangas"     # Default rule to manage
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

```yaml
# Shell commands for UDM Pro rule management
shell_command:
  udm_rule_enable: "python3 /config/udm_rule_manager.py enable"
  udm_rule_disable: "python3 /config/udm_rule_manager.py disable"
  udm_rule_toggle: "python3 /config/udm_rule_manager.py toggle"
  udm_rule_status: "python3 /config/udm_rule_manager.py status"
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
