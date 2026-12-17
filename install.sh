#!/usr/bin/env bash
set -e

echo "=== Installing TARS-X system dependencies ==="
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip i2c-tools espeak-ng portaudio19-dev flac libopenjp2-7

echo "=== Enabling I2C interface ==="
sudo raspi-config nonint do_i2c 0 || true

echo "=== Creating Python virtual environment ==="
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "=== Done! Run 'source venv/bin/activate && python3 scripts/test_hardware.py' ==="
