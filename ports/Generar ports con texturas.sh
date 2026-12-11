#!/bin/sh
base="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec python3 "$base/PortCraft/instalar_clasicos.py" "$base/PortCraft-20-texturas-originales.zip"
