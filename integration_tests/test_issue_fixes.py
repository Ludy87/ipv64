"""Regression checks for IPv64 DNS records and economy mode."""

from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from custom_components.ipv64.coordinator import IPv64DataUpdateCoordinator


class EconomyTests(unittest.IsolatedAsyncioTestCase):
    """Check address-family comparisons without network requests."""

    def setUp(self) -> None:
        """Suppress Home Assistant notifications and retry delays."""
        for target in ("async_dismiss", "async_create"):
            patcher = patch(f"custom_components.ipv64.coordinator.{target}")
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch("custom_components.ipv64.coordinator.RETRY_ATTEMPTS", 1)
        patcher.start()
        self.addCleanup(patcher.stop)

    async def test_only_changed_family_is_updated(self) -> None:
        """Only send the address family that changed."""
        coordinator = MagicMock(spec=IPv64DataUpdateCoordinator)
        coordinator.hass = MagicMock()
        coordinator.config_entry = SimpleNamespace(entry_id="test", data={"domain": "example.ipv64.net"})
        coordinator.data = {
            "subdomains": [
                {"domain": "example.ipv64.net", "type": "A", "ip_address": "192.0.2.1"},
                {"domain": "example.ipv64.net", "type": "AAAA", "ip_address": "2001:db8::1"},
            ]
        }
        session = MagicMock()
        responses = []
        for address in ("192.0.2.1", "2001:db8::2"):
            response = MagicMock()
            response.raise_for_status = MagicMock()
            response.text = AsyncMock(return_value=address)
            responses.append(response)
        session.get.return_value.__aenter__.side_effect = responses
        result = await IPv64DataUpdateCoordinator.check_ip_equal(coordinator, session, {"A", "AAAA"})
        assert result == {"ip6": "2001:db8::2"}

    async def test_invalid_response_does_not_trigger_update(self) -> None:
        """Skip updates when the address check fails."""
        coordinator = MagicMock(spec=IPv64DataUpdateCoordinator)
        coordinator.hass = MagicMock()
        coordinator.config_entry = SimpleNamespace(entry_id="test", data={"domain": "example.ipv64.net"})
        coordinator.data = {"subdomains": []}
        session = MagicMock()
        response = session.get.return_value.__aenter__.return_value
        response.raise_for_status = MagicMock()
        response.text = AsyncMock(return_value="unavailable")
        result = await IPv64DataUpdateCoordinator.check_ip_equal(coordinator, session, {"AAAA"})
        assert result == {}

    async def test_unchanged_ipv6_is_compared_as_an_address(self) -> None:
        """Equivalent IPv6 spellings must not consume an update."""
        coordinator = MagicMock(spec=IPv64DataUpdateCoordinator)
        coordinator.hass = MagicMock()
        coordinator.config_entry = SimpleNamespace(entry_id="test", data={"domain": "example.ipv64.net"})
        coordinator.data = {"subdomains": [
            {"domain": "example.ipv64.net", "type": "AAAA", "ip_address": "2001:db8:0:0:0:0:0:1"}
        ]}
        session = MagicMock()
        response = session.get.return_value.__aenter__.return_value
        response.raise_for_status = MagicMock()
        response.text = AsyncMock(return_value="2001:db8::1\n")
        result = await IPv64DataUpdateCoordinator.check_ip_equal(coordinator, session, {"AAAA"})
        assert result == {}

    async def test_both_changed_families_are_returned(self) -> None:
        """Include both changes in one updater request."""
        coordinator = MagicMock(spec=IPv64DataUpdateCoordinator)
        coordinator.hass = MagicMock()
        coordinator.config_entry = SimpleNamespace(entry_id="test", data={"domain": "example.ipv64.net"})
        coordinator.data = {"subdomains": [
            {"domain": "example.ipv64.net", "type": "A", "ip_address": "192.0.2.1"},
            {"domain": "example.ipv64.net", "type": "AAAA", "ip_address": "2001:db8::1"},
        ]}
        session = MagicMock()
        responses = []
        for address in ("192.0.2.2", "2001:db8::2"):
            response = MagicMock()
            response.raise_for_status = MagicMock()
            response.text = AsyncMock(return_value=address)
            responses.append(response)
        session.get.return_value.__aenter__.side_effect = responses
        result = await IPv64DataUpdateCoordinator.check_ip_equal(coordinator, session, {"A", "AAAA"})
        assert result == {"ip": "192.0.2.2", "ip6": "2001:db8::2"}


if __name__ == "__main__":
    unittest.main()
