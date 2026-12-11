import datetime
import unittest

import test.fakeswi  # noqa
from test.swirecorder import install

from riscos_toolbox.objects.fileinfo import FileInfo, _ro_epoch

OBJ = 0x1004


class TestFileInfo(unittest.TestCase):
    def setUp(self):
        self.fileinfo = FileInfo(OBJ, "FileInfo")
        self.when = datetime.datetime(2021, 3, 14, 15, 9, 26, 530000, datetime.timezone.utc)
        self.centiseconds = int((self.when - _ro_epoch).total_seconds() * 100)

    def test_get_date(self):
        def fill(args):
            args[5][0] = self.centiseconds & 0xffffffff
            args[5][1] = self.centiseconds >> 32

        install(self, [fill])
        self.assertEqual(self.fileinfo.date, self.when)

    def test_set_date(self):
        def check(args):
            low, high = args[5][0], args[5][1]
            self.assertEqual(low + (high << 32), self.centiseconds)

        rec = install(self, [check])
        self.fileinfo.date = self.when
        self.assertEqual(rec.calls[0][4], FileInfo.SetDate)


if __name__ == '__main__':
    unittest.main()
