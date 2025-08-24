# Home Assistant Integration for UDM Pro Rule Manager

This directory contains complete Home Assistant integration files for the UDM Pro Rule Manager.

## Quick Start

1. **Copy the Python script** to your Home Assistant config directory:
   ```bash
   cp ../udm_rule_manager.py /config/
   chmod +x /config/udm_rule_manager.py
   ```

2. **Add configuration** to your `configuration.yaml`:
   ```bash
   cat configuration.yaml >> /config/configuration.yaml
   ```

3. **Add automations** (choose one method):
   ```bash
   # Method 1: Append to existing automations.yaml
   cat automations.yaml >> /config/automations.yaml
   
   # Method 2: Or add via Home Assistant UI
   # Copy the automation configs from automations.yaml into the UI
   ```

4. **Add dashboard cards** via Home Assistant UI:
   - Go to your dashboard
   - Click "Edit Dashboard"
   - Add new cards using the YAML from `dashboard-cards.yaml`

5. **Set environment variables** in Home Assistant (optional):
   ```yaml
   # In configuration.yaml - change UDM Pro IP if different from 192.168.1.1
   shell_command:
     udm_rule_enable: "UDM_HOST=192.168.1.1 python3 /config/udm_rule_manager.py enable"
     udm_rule_disable: "UDM_HOST=192.168.1.1 python3 /config/udm_rule_manager.py disable"
   ```

6. **Restart Home Assistant** to load the new configuration.

## File Overview

| File | Purpose | Required |
|------|---------|----------|
| `configuration.yaml` | Core entities and shell commands | ✅ Yes |
| `automations.yaml` | Automated rule scheduling and triggers | Optional |
| `dashboard-cards.yaml` | Dashboard UI cards and controls | Optional |
| `README.md` | This documentation file | Reference |

## Configuration Details

### Shell Commands
The `configuration.yaml` includes these shell commands:
- `udm_rule_enable` - Enable the default rule
- `udm_rule_disable` - Disable the default rule  
- `udm_rule_toggle` - Toggle the default rule
- `udm_rule_status` - Check rule status

### Input Controls
- `input_boolean.udm_rule_blocking` - Main toggle for app blocking
- `input_select.udm_rule_selector` - Dropdown to select which rule to manage
- Additional toggles for specific rules (gaming, social media)

### Sensors
- `sensor.udm_rule_status` - Shows current rule status (Active/Inactive)
- Updates every 60 seconds via command_line platform

## Automation Examples

### Basic Toggle
When you toggle the input_boolean, it automatically runs the enable/disable command.

### Scheduled Control
- **Bedtime Mode**: Enable blocking at 9 PM
- **Morning Mode**: Disable blocking at 7 AM  
- **Weekend Mode**: Relaxed rules on weekends

### Status Synchronization
Automatically syncs Home Assistant state with actual UDM Pro status every 5 minutes.

## Dashboard Cards

The `dashboard-cards.yaml` includes various card types:

1. **Basic Toggle** - Simple on/off control
2. **Rule Selection** - Choose specific rules to manage
3. **Multiple Rules** - Grid of individual rule toggles
4. **Status Display** - Visual status indicators
5. **Quick Actions** - Preset scenarios (Gaming Time, Study Mode, Bedtime)

## Customization

### Different UDM Pro IP Address
Set the `UDM_HOST` environment variable (default is 192.168.1.1):
```yaml
shell_command:
  udm_rule_enable: "UDM_HOST=192.168.1.100 python3 /config/udm_rule_manager.py enable"
```

### Different Default Rule
Set the `DEFAULT_RULE_NAME` environment variable:
```yaml
shell_command:
  udm_rule_enable: "DEFAULT_RULE_NAME='Block Gaming' python3 /config/udm_rule_manager.py enable"
```

### Custom Rule Names
Update the `input_select` options in `configuration.yaml`:
```yaml
input_select:
  udm_rule_selector:
    options:
      - "Your Custom Rule 1"
      - "Your Custom Rule 2"
      - "Block Streaming"
```

## Troubleshooting

### Commands Not Working
1. **Check SSH keys**: Ensure Home Assistant can SSH to UDM Pro without password
2. **Check script permissions**: `chmod +x /config/udm_rule_manager.py`
3. **Check logs**: Go to Settings > System > Logs in Home Assistant

### Status Sensor Shows "Unknown"
1. **Test command manually**: 
   ```bash
   UDM_HOST=192.168.1.1 python3 /config/udm_rule_manager.py status
   ```
2. **Check command path**: Ensure Python and script are accessible
3. **Review sensor configuration**: Verify the `command_line` sensor setup

### Automations Not Triggering
1. **Check automation logs** in Home Assistant
2. **Verify entity IDs** match between configuration and automations
3. **Test manually** using Developer Tools > Services

### Dashboard Cards Not Showing
1. **Restart Home Assistant** after adding configuration
2. **Check entity availability** in Developer Tools > States
3. **Verify YAML syntax** using Home Assistant's configuration checker

## Security Notes

- SSH keys are used for authentication (no passwords stored)
- Commands run with Home Assistant's user permissions
- Network access limited to internal UDM Pro management interface
- No external internet access required for core functionality

## Advanced Features

### Notifications
Add mobile notifications to automations:
```yaml
action:
  - service: notify.mobile_app_your_phone
    data:
      title: "UDM Pro"
      message: "App blocking enabled"
```

### Conditional Logic
Create more complex rules based on:
- Time of day
- Day of week  
- Other sensor states
- User presence detection

### Integration with Other Systems
- **Node-RED**: Use Home Assistant entities in Node-RED flows
- **Google Home**: Voice control via Google Assistant integration
- **iOS Shortcuts**: Trigger via Home Assistant app shortcuts

## Support

For issues with:
- **UDM Pro Rule Manager**: Check the main script documentation
- **Home Assistant Integration**: Review Home Assistant logs and configuration
- **Network Connectivity**: Verify SSH access and UDM Pro availability