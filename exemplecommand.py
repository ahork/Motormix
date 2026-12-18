#!/usr/bin/env python3
"""MotorMix : PLAY -> faders à 20 %, ESCAPE -> faders à 80 %, SELECT 1 -> quitter.
pip install mido python-rtmidi"""
import time
import mido

PORT_KEY = "FastTrack"
PCT = lambda p: round(511 * p / 100)       # position 9 bits : 0..511

# Touches : (zone, port)
PLAY = (0x09, 7)
ESCAPE = (0x09, 0)
SELECT_1 = (0x00, 1)
LED_ON = 0x40            # 0x50 = clignotant, 0x00 = éteint
LED_OFF = 0x00            # 0x50 = clignotant, 0x00 = éteint

in_name = next(n for n in mido.get_input_names() if PORT_KEY.lower() in n.lower())
out_name = next(n for n in mido.get_output_names() if PORT_KEY.lower() in n.lower())


def cc(out, control, value):
    out.send(mido.Message("control_change", channel=0, control=control, value=value))


def led(out, zone, port, value):
    cc(out, 0x0C, zone)                 # sélection de la zone
    cc(out, 0x2C, port | value)         # port + état de la LED
    time.sleep(0.002)       


def faders_to(out, pos9):
    for strip in range(8):
        cc(out, strip, pos9 >> 2)                    # MSB
        cc(out, 0x20 + strip, (pos9 & 3) << 5)       # LSB
        time.sleep(0.002)


zone = 0
with mido.open_input(in_name) as inp, mido.open_output(out_name) as out:
    print("PLAY = 20 %, ESCAPE = 80 %, SELECT 1 = quitter")
    for msg in inp:
        if msg.type != "control_change":
            continue
        if msg.control == 0x0F:                      # sélection de zone
            zone = msg.value
            print("zone : ")
            print(msg.value)
        elif msg.control == 0x2F and msg.value & 0x40:   # touche appuyée (pas relâchée)
            key = (zone, msg.value & 0x07)
            print("touche : ")
            print(msg.value)
            if key == PLAY:
                print("PLAY -> faders à 80 %")
                faders_to(out, PCT(80))
                led(out, zone, 7, LED_ON)
                led(out, zone, 0, LED_OFF)
            elif key == ESCAPE:
                print("ESCAPE -> faders à 20 %")
                faders_to(out, PCT(20))
                led(out, zone, 7, LED_OFF)
                led(out, zone, 0, LED_ON)
            elif key == SELECT_1:
                print("SELECT 1 -> fin du programme")
                break