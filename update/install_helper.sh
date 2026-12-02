#!/bin/bash
set -euo pipefail

OLD_APP="$1"
NEW_APP="$2"

sleep 2
rm -rf "$OLD_APP"
mv "$NEW_APP" "$OLD_APP"
open "$OLD_APP"
