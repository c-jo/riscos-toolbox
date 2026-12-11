from . import Gadget
from ..events import ToolboxEvent

import ctypes
import swi


class ScrollList(Gadget):
    _type = 0x401a

    GetState     = _type + 0
    SetState     = _type + 1
    AddItem      = _type + 2
    DeleteItems  = _type + 3
    SelectItem   = _type + 4
    DeselectItem = _type + 5
    GetSelected  = _type + 6
    MakeVisible  = _type + 7
    SetColour    = _type + 8
    GetColour    = _type + 9
    SetFont      = _type + 10
    GetItemText  = _type + 11
    CountItems   = _type + 12
    SetItemText  = _type + 13

    Selection = 0x140181

    @property
    def state(self):
        return swi.swi("Toolbox_ObjectMiscOp", "0iIi;I",
                       self.window.id, ScrollList.GetState, self.id)

    @state.setter
    def state(self, state):
        swi.swi("Toolbox_ObjectMiscOp", "0IIIi",
                self.window.id, ScrollList.SetState, self.id, state)

    def add_item(self, text, index):
        swi.swi('Toolbox_ObjectMiscOp', 'IiIis00i',
                0, self.window.id, ScrollList.AddItem, self.id, text, index)

    def delete_items(self, start, end):
        swi.swi('Toolbox_ObjectMiscOp', 'IiIiii',
                0, self.window.id, ScrollList.DeleteItems, self.id, start, end)

    def get_selected(self, offset=-1):
        return swi.swi('Toolbox_ObjectMiscOp', 'IiIii;i',
                       0, self.window.id, ScrollList.GetSelected, self.id, offset)

    def make_visible(self, index):
        swi.swi('Toolbox_ObjectMiscOp', 'IiIii',
                0, self.window.id, ScrollList.MakeVisible, self.id, index)

    def select_item(self, index):
        swi.swi('Toolbox_ObjectMiscOp', 'IiIii',
                0, self.window.id, ScrollList.SelectItem, self.id, index)

    def deselect_item(self, index):
        swi.swi('Toolbox_ObjectMiscOp', 'IiIii',
                0, self.window.id, ScrollList.DeselectItem, self.id, index)

    @property
    def count(self):
        return self._miscop_get_unsigned(ScrollList.CountItems)

    def get_item_text(self, index):
        size = swi.swi('Toolbox_ObjectMiscOp', 'IiIi00i;.....i',
                       0, self.window.id, ScrollList.GetItemText, self.id, index)
        buf = swi.block((size + 3) // 4)
        swi.swi('Toolbox_ObjectMiscOp', 'IiIibii',
                0, self.window.id, ScrollList.GetItemText, self.id, buf, size, index)
        return buf.nullstring()

    def set_item_text(self, index, text):
        swi.swi('Toolbox_ObjectMiscOp', 'IiIisi',
                0, self.window.id, ScrollList.SetItemText, self.id, text, index)

    # A tuple of (foreground, background)
    @property
    def colour(self):
        return swi.swi('Toolbox_ObjectMiscOp', 'IiIi;II',
                       0, self.window.id, ScrollList.GetColour, self.id)

    @colour.setter
    def colour(self, colour):
        fg, bg = colour
        swi.swi('Toolbox_ObjectMiscOp', 'IiIiII',
                0, self.window.id, ScrollList.SetColour, self.id, fg, bg)

    def set_font(self, *args, **kwargs):
        self._miscop_set_font(ScrollList.SetFont, *args, **kwargs)

    @property
    def multisel(self):
        return self.state & 1 != 0

    @multisel.setter
    def multisel(self, multisel):
        self.state = 1 if multisel else 0


class ScrollListSelectionEvent(ToolboxEvent):
    event_id = ScrollList.Selection

    Flags_Set         = 1 << 0
    Flags_DoubleClick = 1 << 1
    Flags_AdjustClick = 1 << 2

    _fields_ = [
        ('sel_flags', ctypes.c_uint32),
        ('item', ctypes.c_int32)
    ]

    @property
    def set(self):
        return self.sel_flags & ScrollListSelectionEvent.Flags_Set != 0

    @property
    def double_click(self):
        return self.sel_flags & ScrollListSelectionEvent.Flags_DoubleClick != 0

    @property
    def adjust_click(self):
        return self.sel_flags & ScrollListSelectionEvent.Flags_AdjustClick != 0
