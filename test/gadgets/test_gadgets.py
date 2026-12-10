import ctypes
import unittest

import test.fakeswi  # noqa
from test.swirecorder import install, toolbox_event

from riscos_toolbox import gadgets
from riscos_toolbox.objects.window import Window
from riscos_toolbox.gadgets.actionbutton import ActionButton
from riscos_toolbox.gadgets.displayfield import DisplayField
from riscos_toolbox.gadgets.optionbutton import OptionButton
from riscos_toolbox.gadgets.popup import PopUp, PopUpAboutToBeShownEvent
from riscos_toolbox.gadgets.scrolllist import ScrollList
from riscos_toolbox.gadgets.slider import Slider
from riscos_toolbox.gadgets.stringset import StringSet, StringSetValueChangedEvent
from riscos_toolbox.gadgets.textarea import TextArea
from riscos_toolbox.gadgets.writablefield import WritableFieldValueChangedEvent

WINDOW = 0x2001
GADGET = 0x10


def make(cls):
    return cls(Window(WINDOW, "Window"), GADGET)


class TestGadgetBase(unittest.TestCase):
    def test_subclasses_are_registered_by_type(self):
        self.assertIs(gadgets._gadgets[ActionButton._type], ActionButton)
        self.assertIs(gadgets._gadgets[TextArea._type], TextArea)
        self.assertIs(gadgets._gadgets[ScrollList._type], ScrollList)

    def test_every_gadget_module_is_registered(self):
        import importlib
        import pkgutil
        for info in pkgutil.iter_modules(gadgets.__path__):
            importlib.import_module('riscos_toolbox.gadgets.' + info.name)
        for cls in gadgets.Gadget.__subclasses__():
            self.assertIs(gadgets._gadgets[cls._type], cls, cls.__name__)

    def test_create(self):
        window = Window(WINDOW, "Window")
        gadget = gadgets.Gadget.create(Slider._type, window, GADGET)
        self.assertIsInstance(gadget, Slider)
        self.assertIs(window.components[GADGET], gadget)

    def test_create_ignores_the_size_in_the_type(self):
        gadget = gadgets.Gadget.create((24 << 16) | Slider._type, Window(WINDOW, "W"), GADGET)
        self.assertIsInstance(gadget, Slider)

    def test_get_flag(self):
        install(self, [1 << 31, 0])
        slider = make(Slider)
        self.assertTrue(slider.get_flag(31))
        self.assertFalse(slider.get_flag(31))

    def test_faded(self):
        rec = install(self, [1 << 31])
        self.assertTrue(make(Slider).faded)
        self.assertEqual(rec.calls[0], ('Toolbox_ObjectMiscOp', 'IiIi;I', 0, WINDOW, 64, GADGET))

    def test_set_faded(self):
        rec = install(self, [0, None])
        make(Slider).faded = True
        self.assertEqual(rec.calls[1], ('Toolbox_ObjectMiscOp', 'IiIiI', 0, WINDOW, 65,
                                        GADGET, 1 << 31))


class TestDisplayField(unittest.TestCase):
    def test_justification_flags(self):
        self.assertEqual(DisplayField.LeftJustified, 0)
        self.assertEqual(DisplayField.RightJustified, 2)
        self.assertEqual(DisplayField.Centered, 4)
        self.assertEqual(DisplayField.Justification, 6)
        self.assertEqual(DisplayField.GenerateValueChanged, 1)


class TestActionButton(unittest.TestCase):
    def test_get_click_show(self):
        rec = install(self, [(0x55, 0x2)])
        button = make(ActionButton)
        self.assertEqual(button.click_show, 0x55)
        self.assertEqual(rec.calls[0], ('Toolbox_ObjectMiscOp', 'IiIi;II', 0, WINDOW,
                                        ActionButton.GetClickShow, GADGET))

    def test_get_click_show_flags(self):
        install(self, [(0x55, ActionButton.ShowCentred)])
        self.assertEqual(make(ActionButton).click_show_flags, ActionButton.ShowCentred)

    def test_set_click_show_keeps_the_flags(self):
        rec = install(self, [(0x55, ActionButton.ShowAtPointer), None])
        make(ActionButton).click_show = 0x66
        self.assertEqual(rec.calls[1], ('Toolbox_ObjectMiscOp', 'IiIiII', 0, WINDOW,
                                        ActionButton.SetClickShow, GADGET,
                                        0x66, ActionButton.ShowAtPointer))

    def test_set_click_show_flags_keeps_the_object(self):
        rec = install(self, [(0x55, 0), None])
        make(ActionButton).click_show_flags = ActionButton.ShowTransient
        self.assertEqual(rec.calls[1][4:], (ActionButton.SetClickShow, GADGET,
                                            0x55, ActionButton.ShowTransient))

    def test_show_flags(self):
        self.assertEqual((ActionButton.ShowTransient, ActionButton.ShowCentred,
                          ActionButton.ShowAtPointer), (1, 2, 4))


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


class TestStringSet(unittest.TestCase):
    def test_event_string_fills_the_event_block(self):
        # The string is whatever is left of the (256 byte) toolbox event
        self.assertEqual(ctypes.sizeof(StringSetValueChangedEvent), 256)
        self.assertEqual(ctypes.sizeof(WritableFieldValueChangedEvent), 256)

    def test_long_string(self):
        text = b"x" * 230
        block = toolbox_event(StringSet.ValueChanged, 0, '240s', text)
        event = StringSetValueChangedEvent.from_poll_block(block)
        self.assertEqual(event.new_string, text.decode())

    def test_too_long_flag(self):
        self.assertEqual(StringSet.ValueChanged_TooLong, 1)


class TestTextArea(unittest.TestCase):
    def test_selection_asks_for_text(self):
        # Bit 0 of the flags must be set, otherwise the indices are returned
        def size(args):
            self.assertEqual(args[2], TextArea.SelectionText)
            return 6

        def text(args):
            self.assertEqual(args[2], TextArea.SelectionText)
            self.assertEqual(args[7], 6)

        rec = install(self, [size, text], block_text="Hello")
        self.assertEqual(make(TextArea).selection, "Hello")
        self.assertEqual(len(rec.calls), 2)
        self.assertEqual(TextArea.SelectionText, 1)

    def test_selection_points_do_not_ask_for_text(self):
        rec = install(self, [(3, 9)])
        self.assertEqual(make(TextArea).selection_points, (3, 9))
        self.assertEqual(rec.calls[0][2], 0)

    def test_cursor_is_read_from_r4(self):
        rec = install(self, [42])
        self.assertEqual(make(TextArea).cursor, 42)
        self.assertEqual(rec.calls[0], ('Toolbox_ObjectMiscOp', 'IiIi;....I', 0, WINDOW,
                                        TextArea.GetCursorPosition, GADGET))

    def test_set_cursor(self):
        rec = install(self)
        make(TextArea).cursor = 5
        self.assertEqual(rec.calls[0][4:], (TextArea.SetCursorPosition, GADGET, 5))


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
