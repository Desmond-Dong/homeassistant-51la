"""51.la Analytics integration for Home Assistant."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, PLATFORMS

_LOGGER = logging.getLogger(__name__)

async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the 51.la component."""
    hass.data.setdefault(DOMAIN, {})
    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up 51.la from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = entry.data

    # Test API connection before setting up platforms
    from .api import La51API

    api = La51API(
        mask_id=entry.data["mask_id"],
        access_key=entry.data["access_key"],
        secret_key=entry.data["secret_key"],
    )

    use_secure_sign = entry.data.get("use_secure_sign", False)

    try:
        # Test API connectivity
        _LOGGER.info("Testing 51.la API connectivity for mask_id: %s", entry.data["mask_id"])
        result = await api.get_overview(use_secure_sign=use_secure_sign)
        _LOGGER.info("51.la API test successful. Got %d data fields", len(result) if result else 0)
    except Exception as ex:
        # Close the API session
        await api.close()
        _LOGGER.error("51.la API test failed: %s", ex)
        # Re-raise as ConfigEntryNotReady so Home Assistant will retry
        from homeassistant.exceptions import ConfigEntryNotReady
        raise ConfigEntryNotReady(f"Failed to connect to 51.la API: {ex}") from ex

    # Store API instance for later use
    hass.data[DOMAIN][entry.entry_id] = {
        "api": api,
        "use_secure_sign": use_secure_sign,
        "data": entry.data
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        # Close API session if it exists
        entry_data = hass.data[DOMAIN].pop(entry.entry_id)
        if "api" in entry_data:
            await entry_data["api"].close()
    return unload_ok