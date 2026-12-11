"""Helper for tests: records the SWI calls made through the fake swi module.

    rec = install(self, returns=[...])

`returns` has one entry per expected SWI call. An entry is the value to
return, or a callable which is passed the call's arguments (so it can fill in
a `swi.block`) and whose result is returned. After the test the original
`swi.swi` and `swi.block` are restored.
"""

import sys

import test.fakeswi  # noqa
swi = sys.modules['swi']


class FakeBlock(list):
    """Stand-in for swi.block: a list of words."""

    def __init__(self, size, text=''):
        super().__init__([0] * size)
        self.text = text

    def nullstring(self):
        return self.text


class SwiRecorder:
    def __init__(self, returns=(), block_text=''):
        self.calls = []
        self._returns = list(returns)
        self.block_text = block_text

    def swi(self, *args):
        self.calls.append(args)
        if self._returns:
            ret = self._returns.pop(0)
            return ret(args) if callable(ret) else ret
        return None

    def block(self, size):
        return FakeBlock(size, self.block_text)


def install(testcase, returns=(), block_text=''):
    rec = SwiRecorder(returns, block_text)
    saved = (swi.swi, getattr(swi, 'block', None))
    swi.swi = rec.swi
    swi.block = rec.block

    def restore():
        swi.swi, swi.block = saved
    testcase.addCleanup(restore)
    return rec


def poll_block(*fmt_and_values):
    """Builds a toolbox event poll block from (struct format, values...) pairs."""
    import struct
    block = b''
    for fmt, *values in fmt_and_values:
        block += struct.pack('<' + fmt, *values)
    return block + bytes(256 - len(block))


def toolbox_event(code, flags=0, fmt='', *values):
    """A toolbox event poll block, with extra data after the header."""
    return poll_block(('IiII', 256, 0, code, flags), (fmt, *values))
