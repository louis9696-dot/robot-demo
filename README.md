# Robot v2 Clean Demo

A cleaned and sanitized demo version of a Python automation, message routing/relay, and desktop/web control panel workflow.

> **Sanitization & Safety Note:** All local paths, real Telegram API credentials (`TG_API_ID` / `TG_API_HASH`), session files, log files, live chat/group IDs, public IPs, and real account/client identifiers have been removed or replaced with placeholders for safe sharing.

## Project Structure

* `relay/` — Message relay and rule-matching logic (`relay_main.py`, `relay_bot.py`, `relay_rules.py`, `entry_bridge.py`, `fallback_lookup.py`, `routes.json`, `.env.example`, and `_studio_ui/`)
* `choice/` — Query/check bot logic (`demo_check_bot.py` and `_studio_ui/`)
* `cross_chat_guard.py` — Cross-chat guard utilities
* `remote_switch.py` & `start_switch.sh` — Remote switch / service launcher scripts
* `web_panel.py` — Web control panel entry point
* `.gitignore` — Ignores `.session`, `.log`, `.db`, `.sqlite`, `.bak`, `__pycache__/`, and `.env` files

## Local Setup (For Testing / Running)

1. **Create your local `.env` file** (do not commit `.env` to Git):
   * Copy `relay/.env.example` to `relay/.env`
   * Fill in your own `TG_API_ID` and `TG_API_HASH`

2. **Adjust local paths if running directly**:
   * Replace `/path/to/robot_v2_demo` placeholders with your actual local directory path if executing scripts directly.
   * Note that this snapshot is prepared primarily as a sanitized code/architecture demo and may require path and syntax adjustments before running end-to-end.
