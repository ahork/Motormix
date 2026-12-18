import mido, time

print("IN :", mido.get_input_names())
print("OUT:", mido.get_output_names())

in_name  = next(n for n in mido.get_input_names()  if "FastTrack" in n)
out_name = next(n for n in mido.get_output_names() if "FastTrack" in n)
print("Utilise :", in_name, "/", out_name)

inp, out = mido.open_input(in_name), mido.open_output(out_name)

# Test 1 : le Motormix répond-il au ping ? (réponse attendue : 90 00 7F)
out.send(mido.Message("note_on", note=0, velocity=0))
time.sleep(1)
msgs = list(inp.iter_pending())
print("Réponses au ping :", msgs)

# Test 2 : l'écran obéit-il ?
out.send(mido.Message("sysex", data=[0, 1, 0x0F, 0, 0x11, 0, 0x10, 0x00, *b"HELLO"]))
print("Regarde l'écran : 'HELLO' doit apparaître en haut à gauche")

# Test 3 : écoute brute pendant 20 s, bouge un fader et appuie sur des touches
print("Bouge un fader maintenant...")
t0 = time.time()
while time.time() - t0 < 20:
    for m in inp.iter_pending():
        print(m)
    time.sleep(0.01)