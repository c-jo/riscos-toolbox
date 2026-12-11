"""RISC OS Toolbox - ColourDBox"""

from ..base import Object
from ..events import AboutToBeShownEvent, ToolboxEvent
from enum import Enum
import swi
import ctypes


class Colour(object):
    def __init__(self, blue, green, red):
        self.blue = int(blue)
        self.green = int(green)
        self.red = int(red)


ColourModel = Enum("ColourModel", ["RGB", "CMYK", "HSV"], start=0)


class ColourDbox(Object):
    class_id = 0x829c0
    # Methods
    GetWimpHandle     = 0
    GetDialogueHandle = 1
    SetColour         = 2
    GetColour         = 3
    SetColourModel    = 4
    GetColourModel    = 5
    SetNoneAvailable  = 6
    GetNoneAvailable  = 7
    SetHelpMessage    = 8
    GetHelpMessage    = 9
    # Flags for SetColour
    SelectNoneButton  = 0x00000001
    ClearNoneButton   = 0x00000002
    # Events
    AboutToBeShown    = class_id + 0
    DialogueCompleted = class_id + 1
    ColourSelected    = class_id + 2

    @property
    def get_wimp_handle(self):
        return self._miscop_get_signed(ColourDbox.GetWimpHandle)

    @property
    def get_dialogue_handle(self):
        return self._miscop_get_unsigned(ColourDbox.GetDialogueHandle)

    # Colour descriptor block layout (see ColourPicker): word 0 is the colour as a
    # palette entry (&RRGGBB00), word 1 the size of the extension that follows
    # (zero for none), then the extension (model, then three model values).
    @property
    def colour(self):
        block = swi.block(6)
        swi.swi('Toolbox_ObjectMiscOp', 'IiIbI',
                0, self.id, ColourDbox.GetColour, block, 24)
        word = block[0] & 0xffffffff
        return Colour((word >> 8) & 0xff, (word >> 16) & 0xff, (word >> 24) & 0xff)

    @colour.setter
    def colour(self, colour):
        if colour is None:
            swi.swi('Toolbox_ObjectMiscOp', 'IiI0',
                    ColourDbox.SelectNoneButton, self.id, ColourDbox.SetColour)
        else:
            block = swi.block(2)
            block[0] = ((colour.red & 0xff) << 24) | ((colour.green & 0xff) << 16) \
                | ((colour.blue & 0xff) << 8)
            block[1] = 0  # No extension: just set the RGB value
            swi.swi('Toolbox_ObjectMiscOp', 'IiIb',
                    ColourDbox.ClearNoneButton, self.id, ColourDbox.SetColour, block)

    # The colour model block is the extension size, followed by the extension
    # (the model number and then three values).
    @property
    def colour_model(self):
        block = swi.block(5)
        swi.swi('Toolbox_ObjectMiscOp', 'IiIbI',
                0, self.id, ColourDbox.GetColourModel, block, 20)
        return ColourModel(block[1])

    @colour_model.setter
    def colour_model(self, colour_model):
        block = swi.block(5)
        swi.swi('Toolbox_ObjectMiscOp', 'IiIbI',
                0, self.id, ColourDbox.GetColourModel, block, 20)
        block[0] = max(block[0], 16)
        block[1] = colour_model.value
        swi.swi('Toolbox_ObjectMiscOp', 'IiIb', 0,
                self.id, ColourDbox.SetColourModel, block)

    @property
    def none_available(self):
        return self._miscop_get_signed(ColourDbox.GetNoneAvailable) != 0

    @none_available.setter
    def none_available(self, available):
        self._miscop_set_signed(
            ColourDbox.SetNoneAvailable, 1 if available else 0)

    @property
    def help_message(self):
        return self._miscop_get_string(ColourDbox.GetHelpMessage)

    @help_message.setter
    def help_message(self, message):
        self._miscop_set_string(ColourDbox.SetHelpMessage, message)


# ColourDboxEvents
class ColourDboxAboutToBeShownEvent(AboutToBeShownEvent):
    event_id = ColourDbox.AboutToBeShown


class ColourDboxDialogueCompletedEvent(ToolboxEvent):
    event_id = ColourDbox.DialogueCompleted


class ColourDboxColourSelectedEvent(ToolboxEvent):
    event_id = ColourDbox.ColourSelected
    ColourNoneSelected = 0x00000001
    # The event data is a colour descriptor block (see ColourDbox.colour).
    _fields_ = [("_colour", ctypes.c_uint32),
                ("_extension_size", ctypes.c_int32),
                ("_model", ctypes.c_int32),
                ("_values", ctypes.c_int32 * 3)]

    @property
    def none_selected(self):
        return self.get_flag(ColourDboxColourSelectedEvent.ColourNoneSelected)

    @property
    def model(self):
        return ColourModel(self._model) if self._extension_size >= 4 else None

    @property
    def values(self):
        """The model specific values (percentages), as a tuple."""
        return tuple(self._values)

    @property
    def red(self):
        return (self._colour >> 24) & 0xff

    @property
    def green(self):
        return (self._colour >> 16) & 0xff

    @property
    def blue(self):
        return (self._colour >> 8) & 0xff
