#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$root/extension/icons"
for size in 16 32; do
  rsvg-convert -w "$size" -h "$size" "$root/assets/icon-small.svg" -o "$root/extension/icons/icon$size.png"
done
for size in 48 128; do
  rsvg-convert -w "$size" -h "$size" "$root/assets/icon.svg" -o "$root/extension/icons/icon$size.png"
done
