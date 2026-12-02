# Changelog

## 2.1.0 (2026-12-02)

- Charge mode select per charger controlled by the load manager. The load manager's own
  mode is applied to all chargers, but each charger returns to its default mode when the
  vehicle is unplugged; the new select shows the mode the charger actually uses.
- README: example automation uses a real device id instead of blueprint syntax

## 2.0.2 (2026-10-21)

- Config flow no longer pre-fills the host field
- Fixed documentation and issue tracker URLs in the manifest
- Diagnostics redact NFC tag ids
- README: note that the NFC event exposes the tag id

## 2.0.1 (2026-09-30)

- Brand icons shipped inside the integration (`brand/`)
- Services reject SoC parameters on chargers without vehicle support
- README: badges and supported hardware

## 2.0.0 (2026-09-30)

- Push updates via the charger WebSocket (`local_push`) with polling fallback
- Options flow (WebSocket toggle, poll interval) and reconfigure flow
- Meter detail, session, charge-limit, power-manager and diagnostic entities
- Switches (auto-start, boost, EV wake-up, PV excess), numbers (limits, guaranteed power, target grid power)
- Services: `set_charge_mode`, `set_charge_limits`, `set_external_current`, `inject_soc`, `inject_nfc_tag`
- Event entities (NFC tag, charge session, button), firmware update entity, reboot / DC-fault reset buttons
- Diagnostics, icon translations, quality scale, HACS packaging

## 1.0.0 (2026-09-25)

- Initial release: charge mode select, status/meter sensors, start/stop buttons, external current limit
