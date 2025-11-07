"""Config flow for 51.la integration."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import FlowResult

from .const import DOMAIN, DEFAULT_BASE_URL

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required("mask_id"): str,
        vol.Required("access_key"): str,
        vol.Required("secret_key"): str,
        vol.Optional("use_secure_sign", default=False): bool,
        vol.Optional(CONF_NAME, default="51.la Analytics"): str,
    }
)


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for 51.la."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is None:
            return self.async_show_form(
                step_id="user",
                data_schema=STEP_USER_DATA_SCHEMA,
                description_placeholders={
                    "api_limit": "注意：51.la API每月限制100次调用，本集成设置为每天更新两次（凌晨1点和下午1点），确保不会超出限制。"
                }
            )

        return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)