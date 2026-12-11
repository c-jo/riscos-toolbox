import unittest

import test.fakeswi  # noqa
from test.swirecorder import install, toolbox_event

from riscos_toolbox.objects.window import Window
from riscos_toolbox.gadgets.optionbutton import OptionButton
from riscos_toolbox.gadgets.popup import PopUp, PopUpAboutToBeShownEvent
from riscos_toolbox.gadgets.scrolllist import ScrollList

WINDOW = 0x2001
GADGET = 0x10


def make(cls):
    return cls(Window(WINDOW, "Window"), GADGET)


class TestOptionButton(unittest.TestCase):
    def test_set_font(self):
        rec = install(self)
        make(OptionButton).set_font("Homerton.Bold", size=12)
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIisii', 0, WINDOW,
                                      OptionButton.SetFont, GADGET, "Homerton.Bold", 192, 192)])
        self.assertEqual(OptionButton.SetFont, 198)


class TestPopUp(unittest.TestCase):
    def test_event_with_top_left(self):
        block = toolbox_event(PopUp.AboutToBeShown, 0, 'iiii',
                              0x77, PopUpAboutToBeShownEvent.ShowType_TopLeft, 100, 200)
        event = PopUpAboutToBeShownEvent.from_poll_block(block)
        self.assertEqual(event.menu_id, 0x77)
        self.assertEqual(event.show_type, PopUpAboutToBeShownEvent.ShowType_TopLeft)
        self.assertEqual((event.top_left.x, event.top_left.y), (100, 200))

    def test_event_with_default_position(self):
        block = toolbox_event(PopUp.AboutToBeShown, 0, 'iiii', 0x77, 0, 0, 0)
        event = PopUpAboutToBeShownEvent.from_poll_block(block)
        self.assertIsNone(event.top_left)


class TestScrollList(unittest.TestCase):
    def test_select_and_deselect(self):
        rec = install(self)
        scroll = make(ScrollList)
        scroll.select_item(3)
        scroll.deselect_item(4)
        self.assertEqual(rec.calls, [
            ('Toolbox_ObjectMiscOp', 'IiIii', 0, WINDOW, ScrollList.SelectItem, GADGET, 3),
            ('Toolbox_ObjectMiscOp', 'IiIii', 0, WINDOW, ScrollList.DeselectItem, GADGET, 4)])

    def test_count(self):
        install(self, [12])
        self.assertEqual(make(ScrollList).count, 12)

    def test_get_item_text(self):
        rec = install(self, [6, None], block_text="Hello")
        self.assertEqual(make(ScrollList).get_item_text(2), "Hello")
        self.assertEqual(rec.calls[0][:6], ('Toolbox_ObjectMiscOp', 'IiIi00i;.....i', 0, WINDOW,
                                            ScrollList.GetItemText, GADGET))
        self.assertEqual(rec.calls[0][6], 2)
        self.assertEqual(rec.calls[1][1], 'IiIibii')
        self.assertEqual((rec.calls[1][7], rec.calls[1][8]), (6, 2))   # size, index

    def test_set_item_text(self):
        rec = install(self)
        make(ScrollList).set_item_text(2, "New")
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIisi', 0, WINDOW,
                                      ScrollList.SetItemText, GADGET, "New", 2)])

    def test_colour(self):
        rec = install(self, [(0x11, 0x22), None])
        scroll = make(ScrollList)
        self.assertEqual(scroll.colour, (0x11, 0x22))
        scroll.colour = (0x33, 0x44)
        self.assertEqual(rec.calls[1][4:], (ScrollList.SetColour, GADGET, 0x33, 0x44))


if __name__ == '__main__':
    unittest.main()
