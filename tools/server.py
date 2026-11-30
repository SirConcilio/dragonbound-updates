"""Register an existing Forge host in a published player channel."""
import ipaddress
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit


def configure(pointer, address, build, maintenance):
    address = address.strip()
    if not address or re.search(r"[\s/@?#%\\]", address) or address.endswith(":"):
        raise ValueError("Inserisci solo un indirizzo Minecraft, con porta facoltativa.")
    parts = urlsplit("//" + address)
    host, port = parts.hostname, parts.port
    if not host or port == 0:
        raise ValueError("Host o porta non validi.")
    if ":" in host:
        ipaddress.IPv6Address(host)
        if not re.fullmatch(r"\[[^\]]+\](?::[0-9]+)?", address):
            raise ValueError("Racchiudi l'indirizzo IPv6 tra parentesi quadre.")
    else:
        label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
        if len(host) > 253 or not all(re.fullmatch(label, item) for item in host.rstrip(".").split(".")):
            raise ValueError("Nome host non valido.")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", build):
        raise ValueError("Inserisci la build installata sul server.")
    channel = json.loads(pointer.read_bytes())
    if channel["schema"] != 1 or channel["channel"] != pointer.stem:
        raise ValueError("Indice del canale non valido.")
    channel["server"] = dict(address=address, requiredBuild=build, maintenance=maintenance)
    pointer.write_text(json.dumps(channel, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    channel = os.environ["CHANNEL"]
    if channel not in {"alpha", "staging", "stable"}:
        raise ValueError("Canale non valido.")
    configure(Path("channels") / (channel + ".json"), os.environ["ADDRESS"],
              os.environ["BUILD"], os.environ["MAINTENANCE"].lower() == "true")
