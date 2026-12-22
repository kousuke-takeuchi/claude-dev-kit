---
name: plugin-for-one-off-features
description: Use when a requested feature exists for only one customer, shop, branch or tenant (for example porting a feature found in one legacy branch), to decide whether it belongs in the standard product or in an opt-in plugin, and how to build that plugin without the standard code depending on it.
---

# One-off features become plugins

The standard product stays common to every customer. A feature that only one customer, shop
or legacy branch has is built as an opt-in plugin.

## Classify first

Before designing a feature, classify it as **standard** or **plugin**, and confirm the
classification with the human. Presence in legacy code is a weak signal: legacy branches are
often copied from each other, so "it is in three branches" may still mean "one customer asked for it".

## How a plugin is built

- It lives in its own package (for example `plugins/<name>/`) and is enabled per deployment
  through a list in settings (for example `PLUGINS = [...]`).
- It is switched on per tenant or customer by a feature flag (for example `plugin.<name>`),
  registered automatically and **off by default**. The plugin's API enforces the flag.
- It may depend only on the standard code's public surface: common helpers, the event bus,
  and each app's services and selectors. Never on models or views of other apps directly.
- The standard code never imports a plugin. Extension points (events, registries, hooks) let the
  plugin add behavior; the standard code does not know which plugins exist.
- Its demo or sample data lives inside the plugin.
- Document the plugin mechanism once (for example `docs/internal/plugins.md`) and link to it.

## Review checklist

- [ ] The human confirmed standard vs plugin.
- [ ] `grep` shows no import of the plugin from standard code.
- [ ] The feature flag is off by default and enforced in the API.
- [ ] Tests cover the flag off (feature unavailable) and on.
