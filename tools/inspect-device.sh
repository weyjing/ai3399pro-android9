#!/bin/bash
# Only query the explicitly selected device. Do not change or reboot it.
set -euo pipefail
if [[ $# != 1 || -z $1 ]]; then
    echo 'Usage: tools/inspect-device.sh SERIAL' >&2
    exit 2
fi
query() { adb -s "$1" shell "$2" | tr -d '\r'; }
test "$(adb -s "$1" get-state)" = device
for k in ro.product.model ro.board.platform ro.build.version.sdk ro.build.fingerprint sys.boot_completed service.adb.tcp.port; do
    value=$(query "$1" "getprop $k")
    printf '%s=%s\n' "$k" "$value"
done
test "$(query "$1" 'getprop ro.build.version.sdk')" = 28
test "$(query "$1" 'getprop sys.boot_completed')" = 1
query "$1" 'wm size'
query "$1" 'wm density'
listeners=$(query "$1" 'ss -lnt')
grep -q 'Local Address' <<<"$listeners" || { echo 'Cannot confirm listener list' >&2; exit 1; }
if grep -Eq ':5555[[:space:]]' <<<"$listeners"; then
    echo 'Unexpected TCP 5555 listener' >&2
    exit 1
fi
echo 'Android 9 boot completed. No TCP 5555 listener in the current snapshot.'
