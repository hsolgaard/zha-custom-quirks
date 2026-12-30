"""SONOFF SNZB-01M (Orb) on firmware 1.1.1 or later: the built-in quirk, plus a
"switch actions" setting for each button.

Firmware 1.1.1 (December 2026) added the On/Off Switch Configuration cluster
(0x0007) to each button's endpoint. Its switch_actions attribute (0x0010) sets
what a bound press sends: 0 = On then Off (the default), 1 = Off then On,
2 = Toggle. Toggle means the first press always changes the light, even if it
was switched from somewhere else.

Same buttons, events and triggers as zhaquirks.sonoff.snzb01m. Only applies to
firmware 0x00001101 or later; older firmware keeps the built-in quirk. Remove
this file once the built-in quirk exposes the setting itself.
"""

import zigpy.types as t
from zigpy.quirks.v2 import EntityType
from zigpy.zcl import ClusterType
from zigpy.zcl.clusters.general import OnOffConfiguration

from zhaquirks.builder import ButtonEvent, ButtonEventType, QuirkBuilder
from zhaquirks.const import COMMAND, ENDPOINT_ID
from zhaquirks.sonoff.snzb01m import BUTTONS, TRIGGER_MAP, SonoffButtonCluster
from zhaquirks.const import DOUBLE_PRESS, SHORT_PRESS, TRIPLE_PRESS


class SwitchActions(t.enum8):
    """What a bound press sends (ZCL On/Off Switch Configuration 0x0010)."""

    On_then_Off = 0x00
    Off_then_On = 0x01
    Toggle = 0x02


FIRST_FIRMWARE_WITH_SETTING = 0x00001101

quirk = (
    QuirkBuilder("SONOFF", "SNZB-01M")
    .firmware_version_filter(min_version=FIRST_FIRMWARE_WITH_SETTING, allow_missing=False)
    .replaces(SonoffButtonCluster, endpoint_id=1)
    .replaces(SonoffButtonCluster, endpoint_id=2)
    .replaces(SonoffButtonCluster, endpoint_id=3)
    .replaces(SonoffButtonCluster, endpoint_id=4)
    .device_automation_triggers(
        {
            (trigger, button): {COMMAND: command, ENDPOINT_ID: ep}
            for ep, button in BUTTONS.items()
            for command, trigger in TRIGGER_MAP.items()
        }
    )
)

for ep, button in BUTTONS.items():
    quirk.button_event_numbered(
        number=ep,
        events=[
            ButtonEvent(event_type=ButtonEventType.SINGLE_PRESS, trigger=(SHORT_PRESS, button)),
            ButtonEvent(event_type=ButtonEventType.MULTI_PRESS, trigger=(DOUBLE_PRESS, button), press_count=2),
            ButtonEvent(event_type=ButtonEventType.MULTI_PRESS, trigger=(TRIPLE_PRESS, button), press_count=3),
        ],
        cluster_id=SonoffButtonCluster.cluster_id,
        cluster_type=ClusterType.Server,
        endpoint_id=ep,
    )
    quirk.enum(
        attribute_name=OnOffConfiguration.AttributeDefs.switch_actions.name,
        enum_class=SwitchActions,
        cluster_id=OnOffConfiguration.cluster_id,
        endpoint_id=ep,
        entity_type=EntityType.CONFIG,
        translation_key=f"switch_actions_button_{ep}",
        fallback_name=f"Button {ep} switch actions",
    )

quirk.add_to_registry()
