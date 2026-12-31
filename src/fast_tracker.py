"""The tracker at SF7, for fast_rssi.py."""

import lora
import tracker


def run():
    tracker.serve(lora.connect(spreading_factor=7), 50)
