"""Exercise the converter with generated sample values only."""
import base64
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path


def begin(count, rate=48000):
    return f'MICPCM begin {count} frames, {rate} Hz, 1 channel, 16 bits'


def chunk(index, value, count=36):
    raw = struct.pack('<h', value) * count
    return f'MICPCM {index} {base64.b64encode(raw).decode("ascii")}'


class MicPcmTest(unittest.TestCase):
    def convert(self, lines):
        with tempfile.TemporaryDirectory() as tmp:
            log, wav = Path(tmp, 'run.log'), Path(tmp, 'out.wav')
            log.write_text('\n'.join(lines), encoding='ascii')
            run = subprocess.run([sys.executable, str(Path(__file__).with_name('micpcm2wav.py')),
                                  str(log), str(wav)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            with wave.open(str(wav), 'rb') as raw, wave.open(str(Path(tmp, 'out-loud.wav')), 'rb') as loud:
                size = raw.getnframes()
                self.assertEqual(loud.getnframes(), size)
                self.assertEqual(loud.getframerate(), raw.getframerate())
                samples = struct.unpack(f'<{size}h', raw.readframes(size))
                return raw.getframerate(), list(samples)

    def test_shorter_second_capture(self):
        rate, samples = self.convert([begin(72), chunk(0, 1), chunk(1, 2), 'MICPCM end 2 lines',
                                      begin(3, 16000), chunk(0, -3, 3), 'MICPCM end 1 lines'])
        self.assertEqual(rate, 16000)
        self.assertEqual(samples, [-3] * 3)

    def test_holes_cannot_inherit_previous_samples(self):
        _, samples = self.convert([begin(108), chunk(0, 1), chunk(1, 1), chunk(2, 1),
                                   begin(75), chunk(1, 2)])
        self.assertEqual(samples, [0] * 36 + [2] * 36 + [0] * 3)

    def test_missing_last_line_has_exact_duration(self):
        _, samples = self.convert([begin(37), chunk(0, -7)])
        self.assertEqual(samples, [-7] * 36 + [0])

    def test_final_header_without_samples_does_not_relabel_audio(self):
        self.assertEqual(self.convert([begin(1), chunk(0, 5, 1), begin(2, 8000)]), (48000, [5]))

    def test_headerless_excerpt_and_out_of_order_lines(self):
        self.assertEqual(self.convert([chunk(2, 6, 2), chunk(0, 5)]),
                         (48000, [5] * 36 + [0] * 36 + [6, 6]))

    def test_complete_capture_ends_with_a_partial_line(self):
        self.assertEqual(self.convert([begin(38), chunk(1, 8, 2), chunk(0, 7)]),
                         (48000, [7] * 36 + [8, 8]))

    def test_damaged_line_keeps_the_next_block_at_its_own_offset(self):
        _, samples = self.convert([begin(73), chunk(0, 1), 'MICPCM 1 AQ', chunk(2, 3, 1)])
        self.assertEqual(samples, [1] * 36 + [0] * 36 + [3])

    def test_whole_second_without_the_last_line(self):
        lines = [begin(48000)] + [chunk(i, 7) for i in range(1333)]
        _, samples = self.convert(lines)
        self.assertEqual(len(samples), 48000)
        self.assertEqual(samples[-13:], [7] + [0] * 12)


if __name__ == '__main__':
    unittest.main()
