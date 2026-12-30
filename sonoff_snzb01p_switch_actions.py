"""SONOFF SNZB-01P on firmware 2.2.2 or later: the built-in quirk, plus a
"switch actions" setting.

Firmware 2.2.2 (December 2026) added Zigbee binding support and the On/Off
Switch Configuration cluster (0x0007). Its switch_actions attribute (0x0010)
sets what a single press sends: 0 = On then Off (the default), 1 = Off then On,
2 = Toggle.

Worth knowing: ZHA's built-in quirk reads Home Assistant's button events from
the button's On/Off commands (Toggle = single press, On = double press,
Off = long press). With the default setting a single press alternates On and
Off, so check your single-press automations still fire; with Toggle they do.

Same events and triggers as zhaquirks.sonoff.button (SNZB-01P). Only applies
to firmware 0x00002202 or later; older firmware keeps the built-in quirk.
Remove this file once the built-in quirk exposes the setting itself.
"""

import zigpy.types as t
from zigpy.quirks.v2 import EntityType
from zigpy.zcl import ClusterType
from zigpy.zcl.clusters.general import OnOff, OnOffConfiguration

from zhaquirks.builder import QuirkBuilder
from zhaquirks.sonoff.button import EWELINK_BUTTON_TRIGGERS, _ewelink_button_events


class SwitchActions(t.enum8):
    """What a press sends (ZCL On/Off Switch Configuration 0x0010)."""

    On_then_Off = 0x00
    Off_then_On = 0x01
    Toggle = 0x02


FIRST_FIRMWARE_WITH_SETTING = 0x00002202

(
    QuirkBuilder("eWeLink", "SNZB-01P")
    .firmware_version_filter(min_version=FIRST_FIRMWARE_WITH_SETTING, allow_missing=False)
    .device_automation_triggers(EWELINK_BUTTON_TRIGGERS)
    .button_event(
        events=_ewelink_button_events(hold=True),
        cluster_id=OnOff.cluster_id,
        cluster_type=ClusterType.Client,
        unique_id_suffix="button",
        translation_key="button",
        fallback_name="Button",
    )
    .enum(
        attribute_name=OnOffConfiguration.AttributeDefs.switch_actions.name,
        enum_class=SwitchActions,
        cluster_id=OnOffConfiguration.cluster_id,
        endpoint_id=1,
        entity_type=EntityType.CONFIG,
        translation_key="switch_actions_button",
        fallback_name="Switch actions",
    )
    .add_to_registry()
)
