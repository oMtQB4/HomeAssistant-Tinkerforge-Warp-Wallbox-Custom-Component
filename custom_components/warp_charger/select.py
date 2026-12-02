"""Select entities for WARP chargers."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CHARGE_MODE_MAP,
    CHARGE_MODE_REVERSE_MAP,
    DURATION_LIMIT_MAP,
    DURATION_LIMIT_REVERSE_MAP,
)
from .coordinator import WarpConfigEntry, WarpData, WarpDataUpdateCoordinator
from .entity import WarpEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WarpConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the select entities."""
    coordinator = entry.runtime_data.coordinator
    entities: list[SelectEntity] = [
        WarpChargeModeSelect(entry=entry, coordinator=coordinator)
    ]
    entities.extend(
        WarpChargerChargeModeSelect(entry=entry, coordinator=coordinator, index=i)
        for i in range(len(coordinator.data.charger_charge_modes))
    )
    if "duration" in coordinator.data.limits_default:
        entities.append(WarpDurationLimitSelect(entry=entry, coordinator=coordinator))
    async_add_entities(entities)


def _mode_options(data: WarpData, current: int | None) -> list[str]:
    """Return the modes the charger currently supports, plus the active one."""
    options = [
        CHARGE_MODE_MAP[m] for m in data.supported_charge_modes if m in CHARGE_MODE_MAP
    ]
    active = CHARGE_MODE_MAP.get(current) if current is not None else None
    if active and active not in options:
        options.append(active)
    return options or list(CHARGE_MODE_MAP.values())


class WarpChargeModeSelect(WarpEntity, SelectEntity):
    """Select entity for the power manager charge mode.

    On a load manager this is the mode applied to all controlled chargers;
    each charger falls back to its default mode when the vehicle unplugs.
    """

    _attr_translation_key = "charge_mode"

    def __init__(
        self, *, entry: WarpConfigEntry, coordinator: WarpDataUpdateCoordinator
    ) -> None:
        """Initialize the select."""
        super().__init__(
            entry=entry,
            coordinator=coordinator,
            description=SelectEntityDescription(key="charge_mode"),
        )

    @property
    def options(self) -> list[str]:
        """Return the modes the charger currently supports."""
        data = self.coordinator.data
        return _mode_options(data, data.charge_mode)

    @property
    def current_option(self) -> str | None:
        """Return the active charge mode."""
        return CHARGE_MODE_MAP.get(self.coordinator.data.charge_mode)

    async def async_select_option(self, option: str) -> None:
        """Change the charge mode."""
        await self._async_write(
            self.coordinator.api.set_charge_mode(CHARGE_MODE_REVERSE_MAP[option])
        )


class WarpChargerChargeModeSelect(WarpEntity, SelectEntity):
    """Select entity for the charge mode of one charger the load manager controls."""

    _attr_translation_key = "charger_charge_mode"

    def __init__(
        self,
        *,
        entry: WarpConfigEntry,
        coordinator: WarpDataUpdateCoordinator,
        index: int,
    ) -> None:
        """Initialize the select."""
        super().__init__(
            entry=entry,
            coordinator=coordinator,
            description=SelectEntityDescription(key=f"charger_{index}_charge_mode"),
        )
        self._index = index
        self._attr_translation_placeholders = {
            "charger": coordinator.data.charger_name(index)
        }

    @property
    def _mode(self) -> int | None:
        modes = self.coordinator.data.charger_charge_modes
        return modes[self._index] if self._index < len(modes) else None

    @property
    def available(self) -> bool:
        """Return whether the load manager still controls this charger."""
        return super().available and self._mode is not None

    @property
    def options(self) -> list[str]:
        """Return the modes the load manager currently supports."""
        return _mode_options(self.coordinator.data, self._mode)

    @property
    def current_option(self) -> str | None:
        """Return the charger's active charge mode."""
        mode = self._mode
        return CHARGE_MODE_MAP.get(mode) if mode is not None else None

    async def async_select_option(self, option: str) -> None:
        """Change the charge mode of this charger only."""
        await self._async_write(
            self.coordinator.api.set_charger_charge_mode(
                self._index, CHARGE_MODE_REVERSE_MAP[option]
            )
        )


class WarpDurationLimitSelect(WarpEntity, SelectEntity):
    """Select entity for the default charge duration limit."""

    _attr_translation_key = "duration_limit"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(DURATION_LIMIT_MAP.values())

    def __init__(
        self, *, entry: WarpConfigEntry, coordinator: WarpDataUpdateCoordinator
    ) -> None:
        """Initialize the select."""
        super().__init__(
            entry=entry,
            coordinator=coordinator,
            description=SelectEntityDescription(key="duration_limit"),
        )

    @property
    def current_option(self) -> str | None:
        """Return the configured duration limit."""
        duration = self.coordinator.data.limits_default.get("duration")
        return DURATION_LIMIT_MAP.get(duration) if isinstance(duration, int) else None

    async def async_select_option(self, option: str) -> None:
        """Change the duration limit."""
        data = self.coordinator.data
        await self._async_write(
            self.coordinator.api.set_default_limits(
                {"duration": DURATION_LIMIT_REVERSE_MAP[option]}, data.limits_default
            )
        )
