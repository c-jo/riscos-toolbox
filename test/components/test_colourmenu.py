import unittest

import test.fakeswi  # noqa
from test.swirecorder import install, toolbox_event

from riscos_toolbox.objects.colourmenu import (
    ColourMenu, Colour, ColourMenuSelectionEvent)

OBJ = 0x1002


class TestColourMenu(unittest.TestCase):
    def test_selection_event(self):
        block = toolbox_event(ColourMenu.Selection, 0, 'i', Colour.Yellow.value)
        event = ColourMenuSelectionEvent.from_poll_block(block)
        # This used to recurse until it ran out of stack
        self.assertEqual(event.selection, Colour.Yellow)

    def test_set_colour_passes_an_integer(self):
        rec = install(self)
        ColourMenu(OBJ, "menu").colour = Colour.Red
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIi', 0, OBJ,
                                      ColourMenu.SetColour, Colour.Red.value)])
        self.assertIs(type(rec.calls[0][5]), int)

    def test_get_colour(self):
        install(self, [Colour.Black.value])
        self.assertEqual(ColourMenu(OBJ, "menu").colour, Colour.Black)

    def test_get_colour_none_selected(self):
        install(self, [-1])
        self.assertEqual(ColourMenu(OBJ, "menu").colour, Colour.NoSelection)


if __name__ == '__main__':
    unittest.main()
