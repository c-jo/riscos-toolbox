import unittest

import test.fakeswi  # noqa
from test.swirecorder import install

from riscos_toolbox import gadgets
from riscos_toolbox.objects.window import Window
from riscos_toolbox.gadgets.actionbutton import ActionButton
from riscos_toolbox.gadgets.scrolllist import ScrollList
from riscos_toolbox.gadgets.slider import Slider
from riscos_toolbox.gadgets.textarea import TextArea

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


if __name__ == '__main__':
    unittest.main()
