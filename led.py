#!/usr/bin/env python3
"""MotorMix : allume toutes les LED et met les 8 faders à 50 %. pip install mido python-rtmidi"""
import time
import mido

PORT_KEY = "FastTrack"
LED_ON = 0x00            # 0x50 = clignotant, 0x00 = éteint
FADER_50 = 511           # position 9 bits : 0..511 -> 256 = 50 %

out_name = next(n for n in mido.get_output_names() if PORT_KEY.lower() in n.lower())


def cc(out, control, value):
    out.send(mido.Message("control_change", channel=0, control=control, value=value))


def led(out, zone, port, value=LED_ON):
    cc(out, 0x0C, zone)                 # sélection de la zone
    cc(out, 0x2C, port | value)         # port + état de la LED
    time.sleep(0.002)                   # petite pause pour ne pas saturer le MIDI


def fader(out, strip, pos9):
    cc(out, strip, pos9 >> 2)                    # MSB
    cc(out, 0x20 + strip, (pos9 & 3) << 5)       # LSB
    time.sleep(0.002)


with mido.open_output(out_name) as out:
    # Zones 0..7 : tranches de canal. Ports 1..5 = select, mute, solo, multi, rec/rdy
    # (le port 0 est le capteur de touch du fader, il n'a pas de LED)
    for zone in range(8):
        for port in range(1, 6):
            led(out, zone, port)

    # Zones 8..0x0B : touches gauche, droite, transport/vue, multi. Ports 0..7
    for zone in range(0x08, 0x0C):
        for port in range(8):
            led(out, zone, port)

    # Faders à 50 %
    for strip in range(8):
        fader(out, strip, FADER_50)
        time.sleep(0.02)
            
    # Bonus : texte à l'écran et 7 segments
    hdr = [0x00, 0x01, 0x0F, 0x00, 0x11, 0x00]
    out.send(mido.Message("sysex", data=hdr + [0x10, 0x00] + list(b"ALL LEDS ON - FADERS AT 50%".ljust(40))))
    out.send(mido.Message("sysex", data=hdr + [0x10, 0x28] + list(b"ALL LED%".ljust(40))))
    out.send(mido.Message("sysex", data=hdr + [0x12, 0x03, 0x06, 0x03, 0x01]))   # "50" (ASCII 0x35, 0x30 en nibbles haut/bas)

    print("LED allumées, faders à 50 %.")