"""The program that splits the opening of an app into its parts, on a log that is made up."""

import tempfile
import unittest
from pathlib import Path

from stand_in_guest import Guest
from stand_in_vm import load

vm_split = load("vm_split")
# What libwayland writes with WAYLAND_DEBUG, a line for each word, with the time in milliseconds.
LOG = """[ 1010.000]  -> wl_display#1.get_registry(new id wl_registry#2)
a line of the app itself
[ 1040.500]  -> xdg_wm_base#7.get_xdg_surface(new id xdg_surface#20, wl_surface#19)
[ 1041.000]  -> xdg_surface#20.get_toplevel(new id xdg_toplevel#21)
[ 1042.000]  -> wl_surface#19.commit()
[ 1090.000]  -> wl_surface#19.attach(wl_buffer#30, 0, 0)
[ 1090.100]  -> wl_surface#19.frame(new id wl_callback#31)
[ 1090.200]  -> wl_surface#19.commit()
[ 1106.700] wl_callback#31.done(5)
"""


class SplitTests(unittest.TestCase):
    """The steps from the start to the first picture."""

    def test_a_log_is_split_into_its_steps(self):
        """The commit without a picture is not the first picture."""
        inside = {"__name__": "test"}
        exec(compile(vm_split.SPLIT, "split.py", "exec"), inside)
        self.assertEqual(inside["parts"](LOG, 1000 * 1000), [10.0, 41.0, 90.2, 106.7])
        self.assertEqual(inside["parts"]("nothing", 0), [None] * 4)

    def test_the_table_of_steps_is_kept(self):
        """It lies with the other results."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        guest = Guest(None, folder, folder)
        vm_split.split(guest)
        self.assertTrue((guest.results / "start-parts").exists())


if __name__ == "__main__":
    unittest.main()
