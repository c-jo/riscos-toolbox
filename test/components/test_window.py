import unittest

import test.fakeswi  # noqa
from test.swirecorder import install

from riscos_toolbox.objects.window import Window
from riscos_toolbox.gadgets.slider import Slider

OBJ = 0x1006


class TestWindowGadgets(unittest.TestCase):
    def setUp(self):
        self.window = Window(OBJ, "Window")

    def test_remove_gadget_by_id(self):
        rec = install(self)
        slider = Slider(self.window, 7)   # Registers itself with the window
        self.window.remove_gadget(7)
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIi', 0, OBJ,
                                      Window.RemoveGadget, 7)])
        self.assertNotIn(7, self.window.components)
        self.assertIsNotNone(slider)

    def test_remove_gadget_by_object(self):
        rec = install(self)
        slider = Slider(self.window, 7)
        self.window.remove_gadget(slider)
        self.assertEqual(rec.calls[0][5], 7)  # The component id is sent, not the object
        self.assertNotIn(7, self.window.components)

    def test_remove_gadget_not_tracked(self):
        rec = install(self)
        self.window.remove_gadget(99)
        self.assertEqual(rec.calls[0][5], 99)

    def test_add_gadget_creates_the_python_gadget(self):
        from riscos_toolbox.gadgets import GadgetDefinition
        from riscos_toolbox._types import BBox

        install(self, [0x55])
        definition = GadgetDefinition(0, Slider._type, BBox.zero())
        self.window.add_gadget(definition)
        self.assertIsInstance(self.window.components[0x55], Slider)


if __name__ == '__main__':
    unittest.main()
