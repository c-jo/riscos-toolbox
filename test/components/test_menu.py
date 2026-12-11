import unittest

import test.fakeswi  # noqa
from test.swirecorder import install

from riscos_toolbox.objects.menu import Menu, ClickShow

OBJ = 0x1005
ENTRY = 5


class TestMenuEntry(unittest.TestCase):
    def setUp(self):
        self.entry = Menu(OBJ, "Menu")[ENTRY]

    def test_set_string_passes_all_the_arguments(self):
        rec = install(self)
        self.entry.text = "Hello"
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIis', 0, OBJ,
                                      Menu.SetEntryText, ENTRY, "Hello")])

    def test_help_message(self):
        rec = install(self)
        self.entry.help_message = "Help"
        self.assertEqual(rec.calls[0][4:], (Menu.SetEntryHelpMessage, ENTRY, "Help"))

    def test_submenu_event_uses_the_event_method(self):
        rec = install(self)
        self.entry.submenu_event = 0x1234
        self.assertEqual(rec.calls[0][4:], (Menu.SetSubMenuEvent, ENTRY, 0x1234))

    def test_click_show_transient_flag(self):
        # The SWI flag is bit 0, not the template flag (0x1000)
        self.assertEqual(Menu.ClickShowTransient, 1)

    def test_set_click_show_transient(self):
        rec = install(self)
        self.entry.click_show = ClickShow(0x77, True)
        self.assertEqual(rec.calls, [('Toolbox_ObjectMiscOp', 'IiIiii', 0, OBJ,
                                      Menu.SetClickShow, ENTRY, 0x77, 1)])

    def test_set_click_show_not_transient(self):
        rec = install(self)
        self.entry.click_show = 0x77
        self.assertEqual(rec.calls[0][4:], (Menu.SetClickShow, ENTRY, 0x77, 0))

    def test_get_click_show(self):
        install(self, [(0x77, 1)])
        self.assertEqual(self.entry.click_show, ClickShow(0x77, True))
        install(self, [(0x77, 0)])
        self.assertEqual(self.entry.click_show, ClickShow(0x77, False))


class TestMenuAddEntry(unittest.TestCase):
    def setUp(self):
        self.menu = Menu(OBJ, "Menu")
        self.captured = []

    def capture(self, new_id):
        """A SWI side effect which takes a copy of the template entry, while the
           strings it refers to still exist."""
        def side_effect(args):
            entry = Menu.MenuTemplateEntry.from_address(args[6])
            self.captured.append((args, entry.flags, entry.component, entry.text, entry.max_text,
                                  entry.click_show, entry.submenu_show, entry.submenu_event,
                                  entry.click_event, entry.help_message, entry.max_help))
            return new_id
        return side_effect

    def test_add_returns_the_component_id(self):
        install(self, [self.capture(42)])
        self.assertEqual(self.menu.add_at_end(42, "Item"), 42)

    def test_add_positions(self):
        install(self, [self.capture(1)] * 4)
        self.menu.add_at_end(1, "a")
        self.menu.add_at_beginning(1, "b")
        self.menu.add_before(9, 1, "c")
        self.menu.add_after(9, 1, "d")
        got = [(c[0][2], c[0][5]) for c in self.captured]
        self.assertEqual(got, [(0, Menu.AddEntryAtEnd),
                               (0, Menu.AddEntryAtBeginning),
                               (Menu.AddEntryBefore, 9),
                               (0, 9)])

    def test_add_text(self):
        install(self, [self.capture(1)])
        self.menu.add_at_end(7, "Item")
        (_, flags, component, text, max_text, *rest) = self.captured[0]
        self.assertEqual((flags, component, text, max_text), (0, 7, b"Item", 5))

    def test_add_with_all_options(self):
        install(self, [self.capture(1)])
        self.menu.add_at_end(7, "Item", click_show="Dbox", submenu_show="Sub",
                             submenu_event=0x100, click_event=0x200, help_message="Help me")
        (_, flags, _, _, _, click_show, submenu_show, submenu_event,
         click_event, help_message, max_help) = self.captured[0]
        self.assertEqual(click_show, b"Dbox")
        self.assertEqual(submenu_show, b"Sub")
        self.assertEqual((submenu_event, click_event), (0x100, 0x200))
        self.assertEqual((help_message, max_help), (b"Help me", 8))
        self.assertEqual(flags, Menu.Entry.SubMenu | Menu.Entry.GenerateSubMenuEvent)


if __name__ == '__main__':
    unittest.main()
