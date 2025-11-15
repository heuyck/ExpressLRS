# -*- coding: utf-8 -*-
"""
ESP32-C3 Auto Flash Tool (EdgeTX Passthrough Mode)
Keeps bootpin control logic, can directly enter flashing mode
"""

import os, sys, time, subprocess

# ------------------- Module Check -------------------
try:
    import serial
    from serial.tools import list_ports
except ImportError:
    print("pyserial not detected, please run: pip install pyserial")
    sys.exit(1)


# ------------------- Utility Functions -------------------
def find_radio_serial_port():
    for p in list(list_ports.comports()):
        if p.vid == 0x0483 and p.pid == 0x5740:
            print(f"Found EdgeTX/OpenTX serial port: {p.device}")
            return p.device
    return None

def exec_cli(ser, cmd, expected=None, delay=0.3):
    """Execute a CLI command and check response"""
    ser.write(cmd + b'\n')
    time.sleep(delay)
    data = ser.read_all()
    if data:
        print(f">>> {cmd.decode().strip()}")
        print(data.decode(errors='ignore'))
    if expected and expected.encode() not in data:
        print(f"⚠ Expected response not received: {expected}")
    time.sleep(0.2)

def open_passthrough(port, baud=115200):
    """Full bootpin + power sequence"""
    print("\n=== Enabling passthrough mode ===")
    ser = serial.Serial(port, baud, timeout=0.5)
    ser.flush()
    # step1: stop pulses
    exec_cli(ser, b'set pulses 0', 'pulses stop')
    # step2: power cycle
    exec_cli(ser, b'set rfmod 0 power off')
    time.sleep(1)
    exec_cli(ser, b'set rfmod 0 power on')
    time.sleep(1)
    # step3: waiting wireless bridge
    print('Waiting 7 seconds for wireless bridge configuration to complete...')
    time.sleep(7)
    # step4: bootpin high
    exec_cli(ser, b'set rfmod 0 bootpin 1', 'boot')
    time.sleep(1)
    # step5: bootpin low
    exec_cli(ser, b'set rfmod 0 bootpin 0', 'boot')
    time.sleep(0.5)
    # step6: enter serial passthrough
    cmd = f"serialpassthrough rfmod 0 {baud}\n".encode()
    ser.write(cmd)
    print(f"Sending passthrough command: {cmd.decode().strip()}")
    time.sleep(0.5)
    ser.close()
    print("Passthrough enabled. Ready to flash.\n")

if __name__ == "__main__":
    print("=== ESP32-C3 Auto Flash Tool (EdgeTX) ===\n")

    port = find_radio_serial_port()
    if not port:
        print("No EdgeTX/OpenTX serial port detected. Please connect the device and retry.")
        input("Press Enter to exit...")
        sys.exit(1)

    open_passthrough(port)
    input("Press Enter to exit...")
