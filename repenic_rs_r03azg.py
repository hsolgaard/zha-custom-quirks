"""Repenic RS-R03AZG rocker switch - expose Remote mode in ZHA.

Cluster 0xE00B (endpoint 1), attribute 0x0000 "remoteMode" (enum8), as in the
Zigbee2MQTT definition (zigbee-herdsman-converters PR #13728):
  0 = Load    rocker switches the wired load (L1/L2); endpoint 2 sends nothing
  1 = Remote  load stays powered; rocker sends On/Off from endpoint 2 to its
              group bindings (tested on fw 1.0.5)

Observed on fw 1.0.5:
  - Endpoint 2 only sends to GROUP bindings; unicast (device) bindings are ignored.
  - 12 rocker presses toggle this mode AND clear all group bindings on endpoint 2.
  - ZDO Unbind_req for a group binding returns NO_ENTRY.
"""

from zhaquirks.builder import EntityType, QuirkBuilder
from zhaquirks.clusters import CustomCluster
import zigpy.types as t
from zigpy.zcl.foundation import BaseAttributeDefs, ZCLAttributeDef


class RepenicRemoteMode(t.enum8):
    """Remote controller mode: with load or remote only."""

    Load = 0x00
    Remote = 0x01


class RepenicConfig(CustomCluster):
    """Repenic private cluster 0xE00B."""

    cluster_id = 0xE00B
    name = "Repenic Config"
    ep_attribute = "repenic_config"

    class AttributeDefs(BaseAttributeDefs):
        remote_mode = ZCLAttributeDef(id=0x0000, type=RepenicRemoteMode, access="rw")


(
    QuirkBuilder("Repenic Ltd.", "RS-R03AZG")
    .replaces(RepenicConfig, endpoint_id=1)
    .enum(
        RepenicConfig.AttributeDefs.remote_mode.name,
        RepenicRemoteMode,
        RepenicConfig.cluster_id,
        endpoint_id=1,
        entity_type=EntityType.CONFIG,
        translation_key="remote_mode",
        fallback_name="Remote mode",
    )
    .add_to_registry()
)
