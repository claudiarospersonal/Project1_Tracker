"""Run a program when the board gets power, without a computer."""

import sys
import time

import machine


def run(module):
    time.sleep(2)  # the LoRa needs time to start, it gets power at the same moment
    try:
        module.run()
    except Exception as error:
        sys.print_exception(error)
        time.sleep(2)
        machine.reset()  # try again from the beginning
