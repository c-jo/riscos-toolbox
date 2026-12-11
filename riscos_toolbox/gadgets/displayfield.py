from . import Gadget


class DisplayField(Gadget):
    _type = 448
    SetValue = _type + 0
    GetValue = _type + 1
    SetFont = _type + 2

    # Flags
    GenerateValueChanged = 0x00000001
    LeftJustified = 0x00000000
    RightJustified = 0x00000002
    Centered = 0x00000004
    Justification = 0x00000006

    # Properties
    @property
    def value(self):
        return self._miscop_get_string(DisplayField.GetValue)

    @value.setter
    def value(self, value):
        self._miscop_set_string(DisplayField.SetValue, value)

    # Methods
    def set_font(self, *args, **kwargs):
        self._miscop_set_font(DisplayField.SetFont, *args, **kwargs)
