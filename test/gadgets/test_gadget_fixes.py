import ctypes
import unittest

import test.fakeswi  # noqa
from test.swirecorder import install, toolbox_event

from riscos_toolbox.objects.window import Window
from riscos_toolbox.gadgets.actionbutton import ActionButton
from riscos_toolbox.gadgets.displayfield import DisplayField
from riscos_toolbox.gadgets.stringset import StringSet, StringSetValueChangedEvent
from riscos_toolbox.gadgets.textarea import TextArea
from riscos_toolbox.gadgets.writablefield import WritableFieldValueChangedEvent

WINDOW = 0x2001
GADGET = 0x10


def make(cls):
    return cls(Window(WINDOW, "Window"), GADGET)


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


if __name__ == '__main__':
    unittest.main()
