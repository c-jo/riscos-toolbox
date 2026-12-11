import unittest

import test.fakeswi  # noqa
from test.swirecorder import install, toolbox_event

from riscos_toolbox.objects.colourdbox import (
    ColourDbox, Colour, ColourModel, ColourDboxColourSelectedEvent)

OBJ = 0x1001


class TestColourDbox(unittest.TestCase):
    def setUp(self):
        self.cdbox = ColourDbox(OBJ, "ColourDbox")

    def test_method_numbers(self):
        self.assertEqual(ColourDbox.SetHelpMessage, 8)
        self.assertEqual(ColourDbox.GetHelpMessage, 9)

    def test_get_colour(self):
        def fill(args):
            self.assertEqual(args[:3], ('Toolbox_ObjectMiscOp', 'IiIbI', 0))
            self.assertEqual(args[3:5], (OBJ, ColourDbox.GetColour))
            self.assertEqual(args[6], 24)
            args[5][0] = 0x11223300  # palette entry, &RRGGBB00

        install(self, [fill])
        colour = self.cdbox.colour
        self.assertEqual((colour.red, colour.green, colour.blue), (0x11, 0x22, 0x33))

    def test_set_colour(self):
        rec = install(self)
        self.cdbox.colour = Colour(blue=0x33, green=0x22, red=0x11)
        (call,) = rec.calls
        self.assertEqual(call[:5], ('Toolbox_ObjectMiscOp', 'IiIb',
                                    ColourDbox.ClearNoneButton, OBJ, ColourDbox.SetColour))
        self.assertEqual(list(call[5]), [0x11223300, 0])

    def test_set_colour_none(self):
        rec = install(self)
        self.cdbox.colour = None
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiI0',
                                      ColourDbox.SelectNoneButton, OBJ, ColourDbox.SetColour)])

    def test_get_colour_model(self):
        def fill(args):
            self.assertEqual(args[4], ColourDbox.GetColourModel)  # not GetColour
            args[5][0] = 16
            args[5][1] = ColourModel.CMYK.value

        install(self, [fill])
        self.assertEqual(self.cdbox.colour_model, ColourModel.CMYK)

    def test_set_colour_model(self):
        def current(args):
            args[5][0] = 16
            args[5][2:5] = [10, 20, 30]  # Existing values are preserved

        rec = install(self, [current])
        self.cdbox.colour_model = ColourModel.HSV
        self.assertEqual(rec.calls[0][4], ColourDbox.GetColourModel)
        self.assertEqual(rec.calls[1][:5], ('Toolbox_ObjectMiscOp', 'IiIb', 0, OBJ,
                                            ColourDbox.SetColourModel))
        self.assertEqual(list(rec.calls[1][5]), [16, ColourModel.HSV.value, 10, 20, 30])

    def test_help_message(self):
        rec = install(self, [None], )
        self.cdbox.help_message = "Pick"
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIs', 0, OBJ,
                                      ColourDbox.SetHelpMessage, "Pick")])

    def test_colour_selected_event(self):
        block = toolbox_event(ColourDbox.ColourSelected, 0, 'Iiiiii',
                              0xaabbcc00, 16, ColourModel.RGB.value, 67, 73, 80)
        event = ColourDboxColourSelectedEvent.from_poll_block(block)
        self.assertEqual((event.red, event.green, event.blue), (0xaa, 0xbb, 0xcc))
        self.assertEqual(event.model, ColourModel.RGB)
        self.assertEqual(event.values, (67, 73, 80))
        self.assertFalse(event.none_selected)

    def test_colour_selected_event_none(self):
        block = toolbox_event(ColourDbox.ColourSelected,
                              ColourDboxColourSelectedEvent.ColourNoneSelected,
                              'Iiiiii', 0, 0, 0, 0, 0, 0)
        event = ColourDboxColourSelectedEvent.from_poll_block(block)
        self.assertTrue(event.none_selected)
        self.assertIsNone(event.model)


if __name__ == '__main__':
    unittest.main()
