# ZHA custom quirks

Custom [ZHA](https://www.home-assistant.io/integrations/zha/) quirks I've written for devices in my own home, mostly to expose settings that matter for **direct Zigbee binding**. Each one is meant to be temporary: I submit them to [zha-device-handlers](https://github.com/zigpy/zha-device-handlers) so they become built in, and you can delete the file once they are.

They come out of my two projects:

- [ZHA Bindings Manager](https://github.com/hsolgaard/zha-bindings-manager-integration): create, see and test bindings in Home Assistant.
- [Zigbee Capabilities Database](https://zigbee.solgaard.uk): what devices actually support, from scans and binding tests shared by owners.

## The quirks

| File | Device | Firmware | Adds |
|---|---|---|---|
| `sonoff_snzb01m_switch_actions.py` | SONOFF SNZB-01M (Orb) | 1.1.1 (0x00001101) or later | A "switch actions" setting for each of the four buttons: On then Off (default), Off then On, or Toggle |
| `sonoff_snzb01p_switch_actions.py` | SONOFF SNZB-01P | 2.2.2 (0x00002202) or later | The same setting for its one button |
| `repenic_rs_r03azg.py` | Repenic RS-R03AZG rocker | 1.0.5 | Remote mode: whether the rocker switches its own load or controls what it's bound to (manufacturer cluster 0xE00B, attribute 0x0000), as in Zigbee2MQTT |

**Why switch actions matter:** with the default setting, a bound button remembers whether it last sent On or Off and sends the opposite. Once the light has been switched any other way, the next press does nothing. Toggle fixes that for a single light. SONOFF recommend On/Off for several lights, so they stay in step.

**Older firmware:** the SONOFF quirks only apply on the firmware that has the setting. On older firmware (or if the firmware version isn't known) ZHA keeps using its built-in quirk, so nothing changes.

**SNZB-01P and Home Assistant events:** ZHA's built-in quirk turns the button's On/Off commands into button events (Toggle = single press, On = double press, Off = long press). On firmware 2.2.2 with the default setting, a single press alternates On and Off, so check your single-press automations. With Toggle they work as before.

## Installing

1. Copy the files you need into your custom quirks folder, for example `/config/custom_zha_quirks/`.
2. Point ZHA at that folder in `configuration.yaml`, if you haven't already:

   ```yaml
   zha:
     custom_quirks_path: /config/custom_zha_quirks/
   ```

3. Restart Home Assistant. The device page should show the custom quirk under Zigbee info, and the new settings under Configuration.

**Changing a setting on a battery button:** the button has to be reachable. If the change fails with "device did not respond", press a button and try again. If messages never get through while presses still work (reads and scans time out too), re-pair the button next to the coordinator. ZHA Bindings Manager can restore its bindings afterwards.

## Status

- SNZB-01M: tested on my own Orbs. Submitted to ZHA as [zha-device-handlers #6149](https://github.com/zigpy/zha-device-handlers/pull/6149).
- RS-R03AZG: tested on my own rocker. Submitted to ZHA as [zha-device-handlers #6150](https://github.com/zigpy/zha-device-handlers/pull/6150).
- SNZB-01P: not yet tested on a device, so not submitted yet.

Once a change is built into ZHA, remove the custom file for that device. If you keep it, the SNZB-01M's setting shows up twice, because the names differ slightly.

Tested with ZHA only. Use at your own risk, and please share what you find: a binding test or a scan from your setup helps everyone, through [ZHA Bindings Manager](https://github.com/hsolgaard/zha-bindings-manager-integration) or the [contribute page](https://zigbee.solgaard.uk/contribute.html).
