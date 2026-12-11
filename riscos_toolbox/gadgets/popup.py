# Module implementing the Toolbox's PopUp gadget.

import ctypes
from riscos_toolbox.gadgets import Gadget, GadgetDefinition
from riscos_toolbox.events import ToolboxEvent
from riscos_toolbox._types import Point


class PopUp(Gadget):
    _type = 704

    # Methods
    SetMenu = _type + 0
    GetMenu = _type + 1

    # Events
    AboutToBeShown = 0x8288B  # Window_SWIChunkBase (0x82880) + 11

    # Flags
    GenerateAboutToBeShown = 0x00000001

    @property
    def menu(self):
        return self._miscop_get_unsigned(self.GetMenu)

    @menu.setter
    def menu(self, id):
        self._miscop_set_unsigned(self.SetMenu, id)


class PopUpDefinition(GadgetDefinition):
    _gadget_class = PopUp

    _fields_ = [("menu", ctypes.c_char_p)]


class PopUpAboutToBeShownEvent(ToolboxEvent):
    event_id = PopUp.AboutToBeShown

    ShowType_Default = 0
    ShowType_TopLeft = 2

    _fields_ = [("_menu_id", ctypes.c_int32),
                ("_show_type", ctypes.c_int32),
                ("_pos", Point)]

    @property
    def menu_id(self):
        return self._menu_id

    @property
    def show_type(self):
        return self._show_type

    @property
    def top_left(self):
        return self._pos if self._show_type == PopUpAboutToBeShownEvent.ShowType_TopLeft else None
