"""Tests for tools registry — ALL_TOOLS completeness and dispatch routing."""

import pytest
from collections import Counter
import tools
from tools import (
    application, sites, devices, clients, networks,
    wifi, hotspot, firewall, acl, dns, traffic, supporting, switching,
)


# ---------------------------------------------------------------------------
# Registry integrity
# ---------------------------------------------------------------------------

class TestRegistry:
    def test_total_tool_count(self):
        assert len(tools.ALL_TOOLS) == 79

    def test_no_duplicate_names(self):
        names = [t.name for t in tools.ALL_TOOLS]
        dupes = [n for n, c in Counter(names).items() if c > 1]
        assert dupes == [], f"Duplicate tool names: {dupes}"

    def test_all_tools_have_name_and_schema(self):
        for t in tools.ALL_TOOLS:
            assert t.name, "Tool missing name"
            assert t.input_schema, f"Tool {t.name} missing input_schema"

    def test_tool_names_sets_match_tools(self):
        """Each module's TOOL_NAMES must equal names in its TOOLS list."""
        for mod in [application, sites, devices, clients, networks,
                    wifi, hotspot, firewall, acl, dns, traffic, supporting, switching]:
            declared = {t.name for t in mod.TOOLS}
            assert mod.TOOL_NAMES == declared, \
                f"{mod.__name__}: TOOL_NAMES mismatch"

    def test_dispatch_raises_for_unknown(self):
        with pytest.raises(ValueError, match="Unknown tool"):
            tools.dispatch("nonexistent_tool", {})

    @pytest.mark.parametrize("tool", tools.ALL_TOOLS)
    def test_required_fields_are_in_properties(self, tool):
        """Every required field must appear in properties."""
        schema = tool.input_schema
        required = schema.get("required", [])
        props = schema.get("properties", {})
        missing = [f for f in required if f not in props]
        assert not missing, \
            f"{tool.name}: required fields not in properties: {missing}"


# ---------------------------------------------------------------------------
# Module tool counts
# ---------------------------------------------------------------------------

class TestModuleCounts:
    def test_application(self):  assert len(application.TOOLS) == 1
    def test_sites(self):        assert len(sites.TOOLS) == 1
    def test_devices(self):      assert len(devices.TOOLS) == 8
    def test_clients(self):      assert len(clients.TOOLS) == 3
    def test_networks(self):     assert len(networks.TOOLS) == 6
    def test_wifi(self):         assert len(wifi.TOOLS) == 5
    def test_hotspot(self):      assert len(hotspot.TOOLS) == 11
    def test_firewall(self):     assert len(firewall.TOOLS) == 13
    def test_acl(self):          assert len(acl.TOOLS) == 7
    def test_dns(self):          assert len(dns.TOOLS) == 5
    def test_traffic(self):      assert len(traffic.TOOLS) == 5
    def test_switching(self):    assert len(switching.TOOLS) == 6
    def test_supporting(self):   assert len(supporting.TOOLS) == 8


# ---------------------------------------------------------------------------
# Schema alignment with UniFi Network API v11.1.65
# ---------------------------------------------------------------------------

def _props(mod, name):
    return next(t for t in mod.TOOLS if t.name == name).input_schema


class TestSpecAlignment:
    @pytest.mark.parametrize("name", ["create_dns_policy", "update_dns_policy"])
    def test_dns_covers_every_record_type(self, name):
        props = _props(dns, name)["properties"]
        for f in ("ipv4Address", "ipv6Address", "targetDomain", "mailServerDomain", "text",
                  "serverDomain", "service", "protocol", "port", "priority", "weight", "ipAddress"):
            assert f in props, f"{name} missing {f}"

    @pytest.mark.parametrize("name", ["create_wifi_broadcast", "update_wifi_broadcast"])
    def test_wifi_2g_locks_required(self, name):
        sch = _props(wifi, name)
        for f in ("channel2gLockedTo6", "dtimPeriod2gLockedTo3"):
            assert f in sch["required"]
        for f in ("dnsAssistanceConfiguration", "handoffSuggestionsConfiguration"):
            assert f in sch["properties"]

    @pytest.mark.parametrize("name", ["create_network", "update_network"])
    def test_network_managed_fields(self, name):
        props = _props(networks, name)["properties"]
        for f in ("isolationEnabled", "cellularBackupEnabled", "internetAccessEnabled",
                  "mdnsForwardingEnabled", "zoneId", "deviceId", "ipv4Configuration",
                  "ipv6Configuration"):
            assert f in props, f"{name} missing {f}"

    @pytest.mark.parametrize("name", ["create_firewall_policy", "update_firewall_policy",
                                      "patch_firewall_policy"])
    def test_firewall_report_flow(self, name):
        assert "reportFlowEnabled" in _props(firewall, name)["properties"]

    @pytest.mark.parametrize("name", ["create_acl_rule", "update_acl_rule"])
    def test_acl_mac_network_filter(self, name):
        assert "networkIdFilter" in _props(acl, name)["properties"]
