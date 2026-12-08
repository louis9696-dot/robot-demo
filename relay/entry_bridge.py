import asyncio
import os
import sys
from pathlib import Path

V2_DIR = "/path/to/robot_v2_demo/relay"
if V2_DIR not in sys.path:
    sys.path.insert(0, V2_DIR)

# 自动定位控制台同目录下的 demo_session
here = Path(__file__).resolve().parent
if (here / "demo_session.session").exists():
    os.environ["RELAY_SESSION_NAME"] = str(here / "demo_session")
elif Path("/path/to/robot_v2_demo/relay/demo_session.session").exists():
    os.environ["RELAY_SESSION_NAME"] = "/path/to/robot_v2_demo/relay/demo_session"

os.environ["TG_ROUTES_JSON"] = "/path/to/robot_v2_demo/relay/routes.json"

import relay_main

if __name__ == "__main__":
    asyncio.run(relay_main.main())
