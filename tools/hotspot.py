"""
UniFi Hotspot (Vouchers and Guests)

Endpoints:
  GET    /v1/sites/{siteId}/hotspot/vouchers
  POST   /v1/sites/{siteId}/hotspot/vouchers
  DELETE /v1/sites/{siteId}/hotspot/vouchers
  GET    /v1/sites/{siteId}/hotspot/vouchers/{voucherId}
  DELETE /v1/sites/{siteId}/hotspot/vouchers/{voucherId}
  GET    /v1/sites/{siteId}/hotspot/guests
  DELETE /v1/sites/{siteId}/hotspot/guests
  GET    /v1/sites/{siteId}/hotspot/guests/{guestId}
  DELETE /v1/sites/{siteId}/hotspot/guests/{guestId}
  POST   /v1/sites/{siteId}/hotspot/guests/{guestId}/personal-wifi-password
  DELETE /v1/sites/{siteId}/hotspot/guests/{guestId}/personal-wifi-password
"""

from typing import Any
import mcp.types as types
from client import api, omit

TOOLS = [
    types.Tool(
        name="list_vouchers",
        description="List hotspot vouchers on a site.",
        input_schema={
            "type": "object",
            "properties": {
                "siteId": {"type": "string"},
                "offset": {"type": "integer"},
                "limit":  {"type": "integer", "description": "Default 100"},
                "filter": {"type": "string"},
            },
            "required": ["siteId"],
        },
    ),
    types.Tool(
        name="create_vouchers",
        description="Generate one or more hotspot vouchers.",
        input_schema={
            "type": "object",
            "properties": {
                "siteId":               {"type": "string"},
                "count":                {"type": "integer", "description": "Number of vouchers (default 1)"},
                "name":                 {"type": "string", "description": "Voucher note"},
                "authorizedGuestLimit": {"type": "integer", "description": "Max concurrent guests per voucher"},
                "timeLimitMinutes":     {"type": "integer", "description": "Access duration in minutes"},
                "dataUsageLimitMBytes": {"type": "integer"},
                "rxRateLimitKbps":      {"type": "integer"},
                "txRateLimitKbps":      {"type": "integer"},
            },
            "required": ["siteId", "name", "timeLimitMinutes"],
        },
    ),
    types.Tool(
        name="delete_vouchers",
        description="Delete multiple vouchers by filter expression.",
        input_schema={
            "type": "object",
            "properties": {
                "siteId": {"type": "string"},
                "filter": {"type": "string", "description": "Required filter to select vouchers"},
            },
            "required": ["siteId", "filter"],
        },
    ),
    types.Tool(
        name="get_voucher",
        description="Get details of a specific hotspot voucher.",
        input_schema={
            "type": "object",
            "properties": {
                "siteId":    {"type": "string"},
                "voucherId": {"type": "string"},
            },
            "required": ["siteId", "voucherId"],
        },
    ),
    types.Tool(
        name="delete_voucher",
        description="Delete a specific hotspot voucher.",
        input_schema={
            "type": "object",
            "properties": {
                "siteId":    {"type": "string"},
                "voucherId": {"type": "string"},
            },
            "required": ["siteId", "voucherId"],
        },
    ),
    types.Tool(
        name="list_hotspot_guests",
        description=(
            "List guests whose Hotspot access is active, earliest sign-in first. Each entry is one "
            "guest authorization. At most 10,000 matching guests are returned; narrow with a filter "
            "such as authorization.expiresAt or guestDetails.roomNumber."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "siteId": {"type": "string"},
                "offset": {"type": "integer", "description": "Default 0"},
                "limit":  {"type": "integer", "description": "Default 25, max 200"},
                "filter": {"type": "string"},
            },
            "required": ["siteId"],
        },
    ),
    types.Tool(
        name="get_hotspot_guest",
        description="Get a guest whose Hotspot access is active.",
        input_schema={
            "type": "object",
            "properties": {
                "siteId":  {"type": "string"},
                "guestId": {"type": "string"},
            },
            "required": ["siteId", "guestId"],
        },
    ),
    types.Tool(
        name="end_hotspot_guest_access",
        description=(
            "End the network access of a guest's device, also when it is offline: every active "
            "authorization of the device ends and the device is disconnected."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "siteId":  {"type": "string"},
                "guestId": {"type": "string"},
            },
            "required": ["siteId", "guestId"],
        },
    ),
    types.Tool(
        name="end_hotspot_guests_access",
        description=(
            "End network access for every guest device matching a filter, e.g. "
            "guestDetails.roomNumber.eq('101'), authorization.voucherId.eq(<id>) or "
            "macAddress.eq('aa:bb:cc:dd:ee:ff'). Ends up to 500 devices per call and returns "
            "unauthorizedGuestDeviceCount; repeat until it is 0."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "siteId": {"type": "string"},
                "filter": {"type": "string", "description": "Required filter to select guests"},
            },
            "required": ["siteId", "filter"],
        },
    ),
    types.Tool(
        name="issue_guest_personal_wifi_password",
        description=(
            "Give a Hotspot guest a new generated personal WiFi password; it replaces the current one "
            "on the access points within seconds. Returns 409 when no password can be issued now."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "siteId":  {"type": "string"},
                "guestId": {"type": "string"},
            },
            "required": ["siteId", "guestId"],
        },
    ),
    types.Tool(
        name="revoke_guest_personal_wifi_password",
        description=(
            "Remove a Hotspot guest's personal WiFi password from the access points. The guest's "
            "Hotspot access stays; end the access to stop them getting a new one on the portal."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "siteId":  {"type": "string"},
                "guestId": {"type": "string"},
            },
            "required": ["siteId", "guestId"],
        },
    ),
]

TOOL_NAMES = {t.name for t in TOOLS}


def dispatch(name: str, a: dict) -> Any:
    if name == "list_vouchers":
        return api("GET", f"/sites/{a['siteId']}/hotspot/vouchers", params=omit(a, "siteId"))

    elif name == "create_vouchers":
        return api("POST", f"/sites/{a['siteId']}/hotspot/vouchers", body=omit(a, "siteId"))

    elif name == "delete_vouchers":
        return api("DELETE", f"/sites/{a['siteId']}/hotspot/vouchers",
                   params={"filter": a["filter"]})

    elif name == "get_voucher":
        return api("GET", f"/sites/{a['siteId']}/hotspot/vouchers/{a['voucherId']}")

    elif name == "delete_voucher":
        return api("DELETE", f"/sites/{a['siteId']}/hotspot/vouchers/{a['voucherId']}")

    elif name == "list_hotspot_guests":
        return api("GET", f"/sites/{a['siteId']}/hotspot/guests", params=omit(a, "siteId"))

    elif name == "get_hotspot_guest":
        return api("GET", f"/sites/{a['siteId']}/hotspot/guests/{a['guestId']}")

    elif name == "end_hotspot_guest_access":
        return api("DELETE", f"/sites/{a['siteId']}/hotspot/guests/{a['guestId']}")

    elif name == "end_hotspot_guests_access":
        return api("DELETE", f"/sites/{a['siteId']}/hotspot/guests",
                   params={"filter": a["filter"]})

    elif name == "issue_guest_personal_wifi_password":
        return api("POST",
                   f"/sites/{a['siteId']}/hotspot/guests/{a['guestId']}/personal-wifi-password")

    elif name == "revoke_guest_personal_wifi_password":
        return api("DELETE",
                   f"/sites/{a['siteId']}/hotspot/guests/{a['guestId']}/personal-wifi-password")
