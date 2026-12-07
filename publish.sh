#!/usr/bin/env bash
# Build the gated single-file page: gated/index.html, encrypted with Staticrypt.
set -euo pipefail
cd "$(dirname "$0")"

python3 build.py

rm -rf gated
mkdir -p gated/vendor
cp build/index.html gated/index.html
rsync -a vendor/fonts gated/vendor/

npx --yes staticrypt@3.5.4 gated/index.html \
  --password flex \
  --directory gated \
  --remember 0 \
  --short \
  --template gate-template.html \
  --template-title "DashFlexDemand" \
  --template-instructions "Demand-side resources by country, costed against the hours the system needs them. Enter the passphrase to open the dashboard." \
  --template-button "Open dashboard" \
  --template-placeholder "Enter passphrase" \
  --template-remember "Remember this device" \
  --template-error "That passphrase is not right. Try again."

cp gated/index.html index.html

echo "--- published ---"
du -h index.html
