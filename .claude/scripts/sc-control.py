#!/usr/bin/env python3
"""Send requests to a running SolidCraft's control channel.

Each argument is "method" or "method {json params}", sent in order on one connection:
    sc-control.py 'ui.click {"x":393,"y":98}' 'ui.screenshot {"path":"/tmp/shot.png"}'
The port is SOLIDCRAFT_CONTROL_PORT, 7878 by default. The protocol is in
solidcraft/docs/control-protocol.md.
"""

import json
import os
import pathlib
import socket
import sys

port = int(os.environ.get("SOLIDCRAFT_CONTROL_PORT", "7878"))
data = pathlib.Path(os.environ.get("XDG_DATA_HOME") or pathlib.Path.home() / ".local/share")
token = (data / "solidcraft/control" / f"{port}.token").read_text().strip()
stream = socket.create_connection(("127.0.0.1", port), timeout=60).makefile("rw")
for i, arg in enumerate(sys.argv[1:], 1):
    method, _, params = arg.partition(" ")
    request = {"id": i, "method": method, "params": json.loads(params or "{}")}
    if i == 1:
        request["token"] = token
    stream.write(json.dumps(request) + "\n")
    stream.flush()
    print(stream.readline().strip())
