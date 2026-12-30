"""How measure-niri.py reads what the kernel tells it."""
import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("measure_niri", Path(__file__).parents[1] / "scripts/measure-niri.py")
measure = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(measure)

LINE = "  niri-900  [001] d..1.  {}: virtio_gpu_cmd_queue: vdev=3 vq=0 name=control type={} flags=0x1\n"


class MeasureNiriTests(unittest.TestCase):
    """The readers, which need no running desktop."""

    def test_a_picture_is_a_flush_after_the_action(self):
        """Other commands of the card, and pictures from before, do not count."""
        trace = LINE.format("10.5", "0x104") + LINE.format("11.25", "0x105") + LINE.format("11.5", "0x104")
        self.assertEqual(measure.flushes(trace, 11), [11.5])
        self.assertEqual(measure.flushes(trace, 12), [])

    def test_memory_is_in_megabytes(self):
        """The kernel counts in kB."""
        smaps = "55d0-7ffd ---p 00000000 00:00 0 [rollup]\nRss:   103936 kB\nPrivate_Dirty:   24678 kB\n"
        self.assertEqual([measure.megabytes(smaps, kind) for kind in measure.MEMORY.values()], [101.5, 24.1])

    def test_a_name_with_brackets_does_not_move_the_columns(self):
        """User and system time are the 14th and 15th values of /proc/PID/stat."""
        stat = "900 (a b) c) S 1 2 3 4 5 6 7 8 9 10 30 12 13 14"
        self.assertEqual(measure.cpu_ticks(stat), 42)


if __name__ == "__main__":
    unittest.main()
