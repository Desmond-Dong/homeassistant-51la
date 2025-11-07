"""API client for 51.la."""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import random
import string
import time
from typing import Any, Dict

import aiohttp

_LOGGER = logging.getLogger(__name__)


class La51API:
    """API client for 51.la."""

    def __init__(self, mask_id: str, access_key: str, secret_key: str, base_url: str = "https://v6-open.51.la") -> None:
        """Initialize the API client."""
        self.mask_id = mask_id
        self.access_key = access_key
        self.secret_key = secret_key
        self.base_url = base_url
        self._session: aiohttp.ClientSession | None = None

    def _generate_nonce(self) -> str:
        """Generate 4-digit random string using official method."""
        return ''.join(random.sample(string.ascii_letters + string.digits, 4))

    def _generate_timestamp(self) -> int:
        """Generate 13-digit timestamp as integer."""
        return int(time.time() * 1000)

    def _generate_sign(self, nonce: str, timestamp: int) -> str:
        """Generate sign using official SHA256 method."""
        # According to official example: accessKey=xxx&nonce=xxx&secretKey=xxx&timestamp=xxx
        sign_string = f"accessKey={self.access_key}&nonce={nonce}&secretKey={self.secret_key}&timestamp={timestamp}"
        sign = str(hashlib.sha256(sign_string.encode("utf8")).hexdigest()).upper()
        _LOGGER.debug("Generated sign string: %s", sign_string)
        _LOGGER.debug("Generated sign hash: %s", sign)
        return sign

    def _generate_request_params(self, use_secure_sign: bool = False) -> Dict[str, Any]:
        """Generate request parameters."""
        nonce = self._generate_nonce()
        timestamp = self._generate_timestamp()
        sign = self._generate_sign(nonce, timestamp)

        params = {
            "maskId": self.mask_id,
            "accessKey": self.access_key,
            "nonce": nonce,
            "timestamp": timestamp,
            "sign": sign,
        }

        _LOGGER.debug("Generated request params: maskId=%s, nonce=%s, timestamp=%s",
                     self.mask_id, nonce, timestamp)
        return params

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session

    async def close(self) -> None:
        """Close HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def get_overview(self, use_secure_sign: bool = False) -> Dict[str, Any]:
        """Get overview data from 51.la API."""
        session = await self._get_session()
        params = self._generate_request_params(use_secure_sign)

        url = f"{self.base_url}/open/overview/get"
        headers = {"Content-Type": "application/json"}

        _LOGGER.info("Making 51.la API call to: %s", url)
        _LOGGER.info("Request details - maskId: %s, accessKey: %s, secretKey: %s, nonce: %s, timestamp: %s",
                    self.mask_id, self.access_key[:10] + "...", self.secret_key[:10] + "...", params["nonce"], params["timestamp"])
        _LOGGER.info("Sign: %s (length: %d)", params["sign"][:20] + "...", len(params["sign"]))
        _LOGGER.debug("Full API request params: %s", params)

        try:
            # Use data=json.dumps(params) to match official example exactly
            json_data = json.dumps(params)
            async with session.post(url, data=json_data, headers=headers, timeout=30) as response:
                response.raise_for_status()
                response_text = await response.text()

                _LOGGER.info("51.la API response status: %s", response.status)
                _LOGGER.debug("51.la API raw response: %s", response_text)

                # Parse JSON response
                try:
                    data = json.loads(response_text)
                except json.JSONDecodeError as err:
                    _LOGGER.error("Failed to parse JSON response: %s", err)
                    _LOGGER.error("Raw response text: %s", response_text)
                    raise ValueError(f"Invalid JSON response: {err}")

                _LOGGER.info("51.la API response: success=%s, code=%s",
                           data.get("success"), data.get("code"))
                _LOGGER.debug("API parsed response data: %s", data)

                if not data.get("success"):
                    raise ValueError(f"API error: {data.get('code')} - {data.get('message')}")

                return data.get("bean", {})
        except asyncio.TimeoutError:
            _LOGGER.error("51.la API request timeout")
            raise ValueError("Request timeout")
        except aiohttp.ClientError as err:
            _LOGGER.error("51.la API HTTP error: %s", err)
            # Special handling for 401 errors
            if hasattr(err, 'status') and err.status == 401:
                _LOGGER.error("Authentication failed! Please check:")
                _LOGGER.error("1. maskId is correct: %s", self.mask_id)
                _LOGGER.error("2. accessKey is valid (starts with: %s)", self.access_key[:10] + "...")
                _LOGGER.error("3. API access is enabled in 51.la backend")
                _LOGGER.error("4. IP whitelist allows access from your Home Assistant")
                _LOGGER.error("5. Security settings match your configuration (use_secure_sign=%s)", use_secure_sign)
            raise ValueError(f"HTTP error: {err}")
        except Exception as err:
            _LOGGER.error("51.la API unexpected error: %s", err)
            raise