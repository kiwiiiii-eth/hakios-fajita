#!/usr/bin/env python3
"""The microphone's second (adsp8=225, step 25: "MICPCM" lines of base64 in a run's log) as WAV files.

usage: micpcm2wav.py LOG OUT.wav     -> OUT.wav (as heard) and OUT-loud.wav (scaled to a peak of -3 dBFS)

Use the last capture with sample lines. Lost lines are silence, including a
missing final line when the frame count is available.
"""
import base64
import binascii
import re
import struct
import sys
import wave

LINE_BYTES = 72
MAX_FRAMES = 48000  # MIC_KEEP_FRAMES in the OnePlus 6T audio driver


def main():
    log, out = sys.argv[1], sys.argv[2]
    lines = {}
    rate = 48000
    frames = None
    capture = None
    with open(log, 'rb') as f:
        records = f.read().decode('latin-1').splitlines()
    for raw in records:
        m = re.search(r'MICPCM begin (\d+) frames, (\d+) Hz', raw)
        if m:
            frames, rate = map(int, m.groups())
            lines = {}
            continue
        if 'MICPCM end ' in raw:
            lines, rate, frames = {}, 48000, None
            continue
        m = re.search(r'MICPCM (\d+) ([A-Za-z0-9+/=]+)\s*$', raw)
        if m:
            index = int(m.group(1))
            try:
                block = base64.b64decode(m.group(2), validate=True)
            except binascii.Error:
                continue
            if not 0 < len(block) <= LINE_BYTES or len(block) % 2:
                continue
            lines[index] = block
            # A new header alone must not change the previous take's rate.
            capture = lines, rate, frames
    if capture is None:
        sys.exit('micpcm2wav: no MICPCM lines in ' + log)
    lines, rate, frames = capture
    if frames is None:
        # An excerpt may start after the header. Infer its end from the last line.
        last = max(lines)
        frames = (last * LINE_BYTES + len(lines[last])) // 2
    if not 0 < frames <= MAX_FRAMES or rate <= 0:
        sys.exit('micpcm2wav: invalid capture length or sample rate')
    data = bytearray(frames * 2)
    count = (len(data) + LINE_BYTES - 1) // LINE_BYTES
    missing = 0
    for n in range(count):
        if n not in lines:
            missing += 1
            continue
        offset = n * LINE_BYTES
        block = lines[n][:len(data) - offset]
        data[offset:offset + len(block)] = block
    samples = struct.unpack('<%dh' % frames, data)
    peak = max(1, max(abs(s) for s in samples))
    rms = (sum(s * s for s in samples) / len(samples)) ** 0.5
    for path, scale in ((out, 1.0), (out.replace('.wav', '-loud.wav'), 0.707 * 32767 / peak)):
        with wave.open(path, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(struct.pack('<%dh' % len(samples), *(max(-32768, min(32767, int(s * scale))) for s in samples)))
    print('micpcm2wav: %d samples (%.2f s at %d Hz), RMS %.1f, peak %d; %d of %d lines missing -> %s and its -loud copy (x%.0f)'
          % (len(samples), len(samples) / rate, rate, rms, peak, missing, count, out, 0.707 * 32767 / peak))


if __name__ == '__main__':
    main()
