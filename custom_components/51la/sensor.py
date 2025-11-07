"""Sensor platform for 51.la integration."""
from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any, Dict

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import La51API
from .const import (
    DOMAIN,
    SENSOR_MONTH_PV,
    SENSOR_MONTH_UV,
    SENSOR_MONTH_NEW_USERS,
    SENSOR_MONTH_SV,
    SENSOR_MONTH_IP,
    SENSOR_MONTH_BOUNCE_RATE,
    SENSOR_MONTH_AVG_DURATION,
    SENSOR_TODAY_AVG_DURATION,
    SENSOR_TODAY_BOUNCE_RATE,
    SENSOR_TODAY_NEW_USERS,
    SENSOR_TODAY_PV,
    SENSOR_TODAY_UV,
    SENSOR_TODAY_SV,
    SENSOR_TODAY_IP,
    SENSOR_YESTERDAY_UV,
    SENSOR_YESTERDAY_PV,
    SENSOR_YESTERDAY_NEW_USERS,
    SENSOR_YESTERDAY_SV,
    SENSOR_YESTERDAY_IP,
    SENSOR_YESTERDAY_BOUNCE_RATE,
    SENSOR_YESTERDAY_AVG_DURATION,
    SENSOR_PREDICT_UV,
    SENSOR_PREDICT_PV,
    SENSOR_PREDICT_NEW_USERS,
    SENSOR_PREDICT_SV,
    SENSOR_PREDICT_IP,
    SENSOR_TOP_PV,
    SENSOR_TOP_UV,
    SENSOR_TOP_NEW_USERS,
    SENSOR_TOP_SV,
    SENSOR_TOP_IP,
    SENSOR_TOP_BOUNCE_RATE,
    SENSOR_TOP_AVG_DURATION,
    SENSOR_TOTAL_PV,
    SENSOR_TOTAL_UV,
    SENSOR_TOTAL_NEW_USERS,
    SENSOR_TOTAL_SV,
    SENSOR_TOTAL_IP,
    SENSOR_TOTAL_BOUNCE_RATE,
    SENSOR_TOTAL_AVG_DURATION,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
) -> None:
    """Set up 51.la sensors based on a config entry."""
    # Use the pre-tested API instance from the integration setup
    entry_data = hass.data[DOMAIN][entry.entry_id]
    api = entry_data["api"]
    use_secure_sign = entry_data["use_secure_sign"]

    coordinator = La51DataCoordinator(hass, api, use_secure_sign)

    # Fetch initial data for first-time setup
    try:
        _LOGGER.info("Fetching initial 51.la data for first-time setup")
        await coordinator.async_config_entry_first_refresh()
        _LOGGER.info("Initial 51.la data fetched successfully")
    except Exception as ex:
        _LOGGER.warning("Failed to fetch initial 51.la data: %s", ex)
        # Continue with setup even if initial fetch fails

    sensors = []
    for sensor_type in SENSORS:
        sensors.append(La51Sensor(coordinator, sensor_type, entry))

    async_add_entities(sensors, True)


# Sensor definitions
SENSORS: dict[str, dict[str, Any]] = {
    # Today sensors
    SENSOR_TODAY_UV: {
        "name": "today_uv",
        "icon": "mdi:account-multiple",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "unit": None,
    },
    SENSOR_TODAY_PV: {
        "name": "today_pv",
        "icon": "mdi:eye",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "unit": None,
    },
    SENSOR_TODAY_NEW_USERS: {
        "name": "today_new_users",
        "icon": "mdi:account-plus",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "unit": None,
    },
    SENSOR_TODAY_SV: {
        "name": "today_sv",
        "icon": "mdi:calendar-text",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "unit": None,
    },
    SENSOR_TODAY_IP: {
        "name": "today_ip",
        "icon": "mdi:ip-network",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "unit": None,
    },
    SENSOR_TODAY_BOUNCE_RATE: {
        "name": "today_bounce_rate",
        "icon": "mdi:exit-run",
        "device_class": None,
        "state_class": None,
        "unit": "%",
    },
    SENSOR_TODAY_AVG_DURATION: {
        "name": "today_avg_duration",
        "icon": "mdi:clock",
        "device_class": SensorDeviceClass.DURATION,
        "state_class": None,
        "unit": UnitOfTime.SECONDS,
    },
    # Yesterday sensors
    SENSOR_YESTERDAY_UV: {
        "name": "yesterday_uv",
        "icon": "mdi:account-multiple-outline",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_YESTERDAY_PV: {
        "name": "yesterday_pv",
        "icon": "mdi:eye-outline",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_YESTERDAY_NEW_USERS: {
        "name": "yesterday_new_users",
        "icon": "mdi:account-plus-outline",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_YESTERDAY_SV: {
        "name": "yesterday_sv",
        "icon": "mdi:calendar-text-outline",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_YESTERDAY_IP: {
        "name": "yesterday_ip",
        "icon": "mdi:ip-network-outline",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_YESTERDAY_BOUNCE_RATE: {
        "name": "yesterday_bounce_rate",
        "icon": "mdi:exit-run",
        "device_class": None,
        "state_class": None,
        "unit": "%",
    },
    SENSOR_YESTERDAY_AVG_DURATION: {
        "name": "yesterday_avg_duration",
        "icon": "mdi:clock-outline",
        "device_class": SensorDeviceClass.DURATION,
        "state_class": None,
        "unit": UnitOfTime.SECONDS,
    },
    # Prediction sensors
    SENSOR_PREDICT_UV: {
        "name": "predict_uv",
        "icon": "mdi:trending-up",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_PREDICT_PV: {
        "name": "predict_pv",
        "icon": "mdi:trending-up",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_PREDICT_NEW_USERS: {
        "name": "predict_new_users",
        "icon": "mdi:trending-up",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_PREDICT_SV: {
        "name": "predict_sv",
        "icon": "mdi:trending-up",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_PREDICT_IP: {
        "name": "predict_ip",
        "icon": "mdi:trending-up",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    # Monthly sensors
    SENSOR_MONTH_UV: {
        "name": "month_uv",
        "icon": "mdi:calendar-month",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_MONTH_PV: {
        "name": "month_pv",
        "icon": "mdi:calendar-month",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_MONTH_NEW_USERS: {
        "name": "month_new_users",
        "icon": "mdi:account-plus",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_MONTH_SV: {
        "name": "month_sv",
        "icon": "mdi:calendar-text",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_MONTH_IP: {
        "name": "month_ip",
        "icon": "mdi:ip-network",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_MONTH_BOUNCE_RATE: {
        "name": "month_bounce_rate",
        "icon": "mdi:exit-run",
        "device_class": None,
        "state_class": None,
        "unit": "%",
    },
    SENSOR_MONTH_AVG_DURATION: {
        "name": "month_avg_duration",
        "icon": "mdi:clock",
        "device_class": SensorDeviceClass.DURATION,
        "state_class": None,
        "unit": UnitOfTime.SECONDS,
    },
    # Total sensors
    SENSOR_TOTAL_UV: {
        "name": "total_uv",
        "icon": "mdi:chart-line",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_TOTAL_PV: {
        "name": "total_pv",
        "icon": "mdi:chart-line",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_TOTAL_NEW_USERS: {
        "name": "total_new_users",
        "icon": "mdi:account-plus",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_TOTAL_SV: {
        "name": "total_sv",
        "icon": "mdi:calendar-text",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_TOTAL_IP: {
        "name": "total_ip",
        "icon": "mdi:ip-network",
        "device_class": None,
        "state_class": SensorStateClass.TOTAL,
        "unit": None,
    },
    SENSOR_TOTAL_BOUNCE_RATE: {
        "name": "total_bounce_rate",
        "icon": "mdi:exit-run",
        "device_class": None,
        "state_class": None,
        "unit": "%",
    },
    SENSOR_TOTAL_AVG_DURATION: {
        "name": "total_avg_duration",
        "icon": "mdi:clock",
        "device_class": SensorDeviceClass.DURATION,
        "state_class": None,
        "unit": UnitOfTime.SECONDS,
    },
    # Top records sensors
    SENSOR_TOP_UV: {
        "name": "top_uv",
        "icon": "mdi:trophy",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_TOP_PV: {
        "name": "top_pv",
        "icon": "mdi:trophy",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_TOP_NEW_USERS: {
        "name": "top_new_users",
        "icon": "mdi:trophy",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_TOP_SV: {
        "name": "top_sv",
        "icon": "mdi:trophy",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_TOP_IP: {
        "name": "top_ip",
        "icon": "mdi:trophy",
        "device_class": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "unit": None,
    },
    SENSOR_TOP_BOUNCE_RATE: {
        "name": "top_bounce_rate",
        "icon": "mdi:trophy",
        "device_class": None,
        "state_class": None,
        "unit": "%",
    },
    SENSOR_TOP_AVG_DURATION: {
        "name": "top_avg_duration",
        "icon": "mdi:trophy",
        "device_class": SensorDeviceClass.DURATION,
        "state_class": None,
        "unit": UnitOfTime.SECONDS,
    },
}


class La51DataCoordinator(DataUpdateCoordinator[Dict[str, Any]]):
    """Class to manage fetching data from 51.la API."""

    def __init__(self, hass: HomeAssistant, api: La51API, use_secure_sign: bool = False) -> None:
        """Initialize."""
        self.api = api
        self.use_secure_sign = use_secure_sign
        self._scheduled_updates = []

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=None,  # Disable automatic updates
        )

        # Schedule periodic updates
        self._schedule_periodic_updates()

    def _schedule_periodic_updates(self) -> None:
        """Schedule updates at 8 AM and 8 PM daily."""
        from homeassistant.helpers.event import async_track_time_change

        # Schedule update at 8:00 AM daily
        async_track_time_change(
            self.hass,
            self._scheduled_morning_update,
            hour=8,
            minute=0,
            second=0
        )

        # Schedule update at 8:00 PM daily
        async_track_time_change(
            self.hass,
            self._scheduled_evening_update,
            hour=20,
            minute=0,
            second=0
        )

        _LOGGER.info("Scheduled 51.la API updates at 8:00 AM and 8:00 PM daily")

    async def _scheduled_morning_update(self, now: datetime) -> None:
        """Handle scheduled morning update."""
        _LOGGER.info("Starting scheduled 51.la morning API update at: %s", now.strftime("%Y-%m-%d %H:%M:%S"))
        await self.async_request_refresh()

    async def _scheduled_evening_update(self, now: datetime) -> None:
        """Handle scheduled evening update."""
        _LOGGER.info("Starting scheduled 51.la evening API update at: %s", now.strftime("%Y-%m-%d %H:%M:%S"))
        await self.async_request_refresh()

    async def _async_update_data(self) -> Dict[str, Any]:
        """Update data via library."""
        try:
            _LOGGER.info("Fetching 51.la API data")

            data = await self.api.get_overview(use_secure_sign=self.use_secure_sign)

            _LOGGER.info("51.la API data fetched successfully")

            return data
        except Exception as exception:
            _LOGGER.error("51.la API update failed: %s", exception)
            raise UpdateFailed(f"Error communicating with 51.la API: {exception}") from exception


class La51Sensor(SensorEntity):
    """Representation of a 51.la sensor."""

    def __init__(
        self,
        coordinator: La51DataCoordinator,
        sensor_type: str,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        self.coordinator = coordinator
        self.sensor_type = sensor_type
        self.config_entry = config_entry
        # Set entity name with Chinese names
        name_map = {
            SENSOR_TODAY_UV: "今日访客数",
            SENSOR_TODAY_PV: "今日浏览量",
            SENSOR_TODAY_NEW_USERS: "今日新访客数",
            SENSOR_TODAY_SV: "今日会话数",
            SENSOR_TODAY_IP: "今日IP数",
            SENSOR_TODAY_BOUNCE_RATE: "今日跳出率",
            SENSOR_TODAY_AVG_DURATION: "今日平均访问时长",
            SENSOR_YESTERDAY_UV: "昨日访客数",
            SENSOR_YESTERDAY_PV: "昨日浏览量",
            SENSOR_YESTERDAY_NEW_USERS: "昨日新访客数",
            SENSOR_YESTERDAY_SV: "昨日会话数",
            SENSOR_YESTERDAY_IP: "昨日IP数",
            SENSOR_YESTERDAY_BOUNCE_RATE: "昨日跳出率",
            SENSOR_YESTERDAY_AVG_DURATION: "昨日平均访问时长",
            SENSOR_PREDICT_UV: "预计访客数",
            SENSOR_PREDICT_PV: "预计浏览量",
            SENSOR_PREDICT_NEW_USERS: "预计新访客数",
            SENSOR_PREDICT_SV: "预计会话数",
            SENSOR_PREDICT_IP: "预计IP数",
            SENSOR_MONTH_UV: "月访客数",
            SENSOR_MONTH_PV: "月浏览量",
            SENSOR_MONTH_NEW_USERS: "月新访客数",
            SENSOR_MONTH_SV: "月会话数",
            SENSOR_MONTH_IP: "月IP数",
            SENSOR_MONTH_BOUNCE_RATE: "月跳出率",
            SENSOR_MONTH_AVG_DURATION: "月平均访问时长",
            SENSOR_TOTAL_UV: "总访客数",
            SENSOR_TOTAL_PV: "总浏览量",
            SENSOR_TOTAL_NEW_USERS: "总新访客数",
            SENSOR_TOTAL_SV: "总会话数",
            SENSOR_TOTAL_IP: "总IP数",
            SENSOR_TOTAL_BOUNCE_RATE: "总跳出率",
            SENSOR_TOTAL_AVG_DURATION: "总平均访问时长",
            SENSOR_TOP_UV: "历史最高访客数",
            SENSOR_TOP_PV: "历史最高浏览量",
            SENSOR_TOP_NEW_USERS: "历史最高新访客数",
            SENSOR_TOP_SV: "历史最高会话数",
            SENSOR_TOP_IP: "历史最高IP数",
            SENSOR_TOP_BOUNCE_RATE: "历史最高跳出率",
            SENSOR_TOP_AVG_DURATION: "历史最高平均访问时长",
        }

        self._attr_name = name_map.get(sensor_type, f"51.la {sensor_type}")
        self._attr_unique_id = f"{config_entry.entry_id}_{sensor_type}"
        self._attr_icon = SENSORS[sensor_type]["icon"]
        self._attr_device_class = SENSORS[sensor_type]["device_class"]
        self._attr_state_class = SENSORS[sensor_type]["state_class"]
        self._attr_native_unit_of_measurement = SENSORS[sensor_type]["unit"]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, config_entry.entry_id)},
            name="51.la Analytics",
            manufacturer="51.la",
            model="Analytics",
        )

    @property
    def native_value(self) -> int | float | None:
        """Return the state of the sensor."""
        data = self.coordinator.data
        if not data:
            return None

        # Today sensors
        if self.sensor_type == SENSOR_TODAY_UV:
            return data.get("curUv")
        elif self.sensor_type == SENSOR_TODAY_PV:
            return data.get("curPv")
        elif self.sensor_type == SENSOR_TODAY_NEW_USERS:
            return data.get("curNewUserCount")
        elif self.sensor_type == SENSOR_TODAY_SV:
            return data.get("curSv")
        elif self.sensor_type == SENSOR_TODAY_IP:
            return data.get("curIp")
        elif self.sensor_type == SENSOR_TODAY_BOUNCE_RATE:
            bounce_rate = data.get("curBounceRate")
            return round(bounce_rate * 100, 2) if bounce_rate is not None else None
        elif self.sensor_type == SENSOR_TODAY_AVG_DURATION:
            duration = data.get("curAvgDuration")
            return round(duration / 1000, 2) if duration is not None else None

        # Yesterday sensors
        elif self.sensor_type == SENSOR_YESTERDAY_UV:
            return data.get("beforeUv")
        elif self.sensor_type == SENSOR_YESTERDAY_PV:
            return data.get("beforePv")
        elif self.sensor_type == SENSOR_YESTERDAY_NEW_USERS:
            return data.get("beforeNewUserCount")
        elif self.sensor_type == SENSOR_YESTERDAY_SV:
            return data.get("beforeSv")
        elif self.sensor_type == SENSOR_YESTERDAY_IP:
            return data.get("beforeIp")
        elif self.sensor_type == SENSOR_YESTERDAY_BOUNCE_RATE:
            bounce_rate = data.get("beforeBounceRate")
            return round(bounce_rate * 100, 2) if bounce_rate is not None else None
        elif self.sensor_type == SENSOR_YESTERDAY_AVG_DURATION:
            duration = data.get("beforeAvgDuration")
            return round(duration / 1000, 2) if duration is not None else None

        # Prediction sensors
        elif self.sensor_type == SENSOR_PREDICT_UV:
            return data.get("predictUv")
        elif self.sensor_type == SENSOR_PREDICT_PV:
            return data.get("predictPv")
        elif self.sensor_type == SENSOR_PREDICT_NEW_USERS:
            return data.get("predictNewUserCount")
        elif self.sensor_type == SENSOR_PREDICT_SV:
            return data.get("predictSv")
        elif self.sensor_type == SENSOR_PREDICT_IP:
            return data.get("predictIp")

        # Monthly sensors
        elif self.sensor_type == SENSOR_MONTH_UV:
            return data.get("monthUv")
        elif self.sensor_type == SENSOR_MONTH_PV:
            return data.get("monthPv")
        elif self.sensor_type == SENSOR_MONTH_NEW_USERS:
            return data.get("monthNewUserCount")
        elif self.sensor_type == SENSOR_MONTH_SV:
            return data.get("monthSv")
        elif self.sensor_type == SENSOR_MONTH_IP:
            return data.get("monthIp")
        elif self.sensor_type == SENSOR_MONTH_BOUNCE_RATE:
            bounce_rate = data.get("monthBounceRate")
            return round(bounce_rate * 100, 2) if bounce_rate is not None else None
        elif self.sensor_type == SENSOR_MONTH_AVG_DURATION:
            duration = data.get("monthAvgDuration")
            return round(duration / 1000, 2) if duration is not None else None

        # Total sensors
        elif self.sensor_type == SENSOR_TOTAL_UV:
            return data.get("totalUv")
        elif self.sensor_type == SENSOR_TOTAL_PV:
            return data.get("totalPv")
        elif self.sensor_type == SENSOR_TOTAL_NEW_USERS:
            return data.get("totalNewUserCount")
        elif self.sensor_type == SENSOR_TOTAL_SV:
            return data.get("totalSv")
        elif self.sensor_type == SENSOR_TOTAL_IP:
            return data.get("totalIp")
        elif self.sensor_type == SENSOR_TOTAL_BOUNCE_RATE:
            bounce_rate = data.get("totalBounceRate")
            return round(bounce_rate * 100, 2) if bounce_rate is not None else None
        elif self.sensor_type == SENSOR_TOTAL_AVG_DURATION:
            duration = data.get("totalAvgDuration")
            return round(duration / 1000, 2) if duration is not None else None

        # Top records sensors
        elif self.sensor_type == SENSOR_TOP_UV:
            return data.get("topUv")
        elif self.sensor_type == SENSOR_TOP_PV:
            return data.get("topPv")
        elif self.sensor_type == SENSOR_TOP_NEW_USERS:
            return data.get("topNewUserCount")
        elif self.sensor_type == SENSOR_TOP_SV:
            return data.get("topSv")
        elif self.sensor_type == SENSOR_TOP_IP:
            return data.get("topIp")
        elif self.sensor_type == SENSOR_TOP_BOUNCE_RATE:
            bounce_rate = data.get("topBounceRate")
            return round(bounce_rate * 100, 2) if bounce_rate is not None else None
        elif self.sensor_type == SENSOR_TOP_AVG_DURATION:
            duration = data.get("topAvgDuration")
            return round(duration / 1000, 2) if duration is not None else None

        return None

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        return self.coordinator.last_update_success

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return additional attributes."""
        data = self.coordinator.data
        if not data:
            return None

        attrs = {}

        # Today sensors attributes
        if self.sensor_type == SENSOR_TODAY_UV:
            attrs["date"] = data.get("curTime")
        elif self.sensor_type == SENSOR_TODAY_PV:
            attrs["date"] = data.get("curTime")
        elif self.sensor_type == SENSOR_TODAY_NEW_USERS:
            attrs["date"] = data.get("curTime")
        elif self.sensor_type == SENSOR_TODAY_SV:
            attrs["date"] = data.get("curTime")
        elif self.sensor_type == SENSOR_TODAY_IP:
            attrs["date"] = data.get("curTime")
        elif self.sensor_type == SENSOR_TODAY_BOUNCE_RATE:
            attrs["date"] = data.get("curTime")
        elif self.sensor_type == SENSOR_TODAY_AVG_DURATION:
            attrs["date"] = data.get("curTime")

        # Yesterday sensors attributes
        elif self.sensor_type == SENSOR_YESTERDAY_UV:
            attrs["date"] = data.get("beforeTime")
        elif self.sensor_type == SENSOR_YESTERDAY_PV:
            attrs["date"] = data.get("beforeTime")
        elif self.sensor_type == SENSOR_YESTERDAY_NEW_USERS:
            attrs["date"] = data.get("beforeTime")
        elif self.sensor_type == SENSOR_YESTERDAY_SV:
            attrs["date"] = data.get("beforeTime")
        elif self.sensor_type == SENSOR_YESTERDAY_IP:
            attrs["date"] = data.get("beforeTime")
        elif self.sensor_type == SENSOR_YESTERDAY_BOUNCE_RATE:
            attrs["date"] = data.get("beforeTime")
        elif self.sensor_type == SENSOR_YESTERDAY_AVG_DURATION:
            attrs["date"] = data.get("beforeTime")

        # Prediction sensors attributes
        elif self.sensor_type == SENSOR_PREDICT_UV:
            attrs["predict_date"] = data.get("predictTime")
        elif self.sensor_type == SENSOR_PREDICT_PV:
            attrs["predict_date"] = data.get("predictTime")
        elif self.sensor_type == SENSOR_PREDICT_NEW_USERS:
            attrs["predict_date"] = data.get("predictTime")
        elif self.sensor_type == SENSOR_PREDICT_SV:
            attrs["predict_date"] = data.get("predictTime")
        elif self.sensor_type == SENSOR_PREDICT_IP:
            attrs["predict_date"] = data.get("predictTime")

        # Top records sensors attributes
        elif self.sensor_type == SENSOR_TOP_UV:
            attrs["record_date"] = data.get("topTimeUv")
        elif self.sensor_type == SENSOR_TOP_PV:
            attrs["record_date"] = data.get("topTimePv")
        elif self.sensor_type == SENSOR_TOP_NEW_USERS:
            attrs["record_date"] = data.get("topTimeNewUserCount")
        elif self.sensor_type == SENSOR_TOP_SV:
            attrs["record_date"] = data.get("topTimeSv")
        elif self.sensor_type == SENSOR_TOP_IP:
            attrs["record_date"] = data.get("topTimeIp")
        elif self.sensor_type == SENSOR_TOP_BOUNCE_RATE:
            attrs["record_date"] = data.get("topTimeBounceRate")
        elif self.sensor_type == SENSOR_TOP_AVG_DURATION:
            attrs["record_date"] = data.get("topTimeAvgDuration")

        return attrs if attrs else None

    async def async_added_to_hass(self) -> None:
        """When entity is added to hass."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self.coordinator.async_add_listener(self._handle_coordinator_update)
        )

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self.async_write_ha_state()