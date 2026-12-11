import ctypes
import unittest

import test.fakeswi  # noqa
from test.swirecorder import install, toolbox_event

from riscos_toolbox.objects.printdbox import (
    PrintDbox, PrintDboxSaveEvent, PrintDboxPrintEvent, PageRange)

OBJ = 0x1003


class TestPrintDbox(unittest.TestCase):
    def setUp(self):
        self.pdbox = PrintDbox(OBJ, "PrintDbox")

    def test_title_returns_the_string(self):
        install(self, [5, None], block_text="Title")
        self.assertEqual(self.pdbox.title, "Title")

    def test_get_page_range(self):
        rec = install(self, [(2, 7)])
        self.assertEqual(self.pdbox.page_range, PageRange(2, 7))
        self.assertEqual(rec.calls[0][4], PrintDbox.GetPageRange)

    def test_set_page_range(self):
        rec = install(self)
        self.pdbox.page_range = PageRange(PrintDbox.PageRangeAll, 0)
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIii', 0, OBJ,
                                      PrintDbox.SetPageRange, -1, 0)])

    def test_save_and_print_events_have_the_same_layout(self):
        self.assertEqual(ctypes.sizeof(PrintDboxSaveEvent), ctypes.sizeof(PrintDboxPrintEvent))

    def test_save_event(self):
        block = toolbox_event(PrintDbox.Save, PrintDbox.PrintSave_Sideways,
                              'iiii', 1, 9, 3, 150)
        event = PrintDboxSaveEvent.from_poll_block(block)
        self.assertEqual((event.start_page, event.finish_page, event.copies, event.scale_factor),
                         (1, 9, 3, 150))
        self.assertTrue(event.sideways)
        self.assertFalse(event.draft)

    def test_print_event(self):
        block = toolbox_event(PrintDbox.Print, PrintDbox.PrintSave_Draft,
                              'iiii', 2, 4, 1, 100)
        event = PrintDboxPrintEvent.from_poll_block(block)
        self.assertEqual((event.start_page, event.finish_page), (2, 4))
        self.assertTrue(event.draft)
        self.assertFalse(event.sideways)


if __name__ == '__main__':
    unittest.main()
