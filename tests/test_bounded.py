import unittest,gzip
from unittest.mock import patch
from mira.unified.bounded import entries,records

def member(name=b"abc.jsonl",kind=b"0",content=b"{}\n"):
    block=bytearray(512)
    block[:len(name)]=name
    block[124:136]=("%011o"%len(content)).encode()+b"\0"
    block[156:157]=kind
    block[257:265]=b"ustar\x0000"
    block[148:156]=("%06o"%(sum(block)+256)).encode()+b"\0 "
    return bytes(block)+content+b"\0"*(-len(content)%512)

def pack(*a):
    return gzip.compress(b"".join(a)+bytes(1024))

class ArchiveTests(unittest.TestCase):
    def test_safe(self):
        data,offsets=entries(pack(member()))
        self.assertEqual(list(records(data,*offsets[0])),[{}])

    def test_invalid(self):
        for name in (b"../a",b"/etc/test",b"C:/test",b"a\\b",b"NUL.txt",b"foo/./test",b"a//b",b"A."):
            with self.assertRaises(ValueError):entries(pack(member(name)))
        for kind in b"12xgLS":
            with self.assertRaises(ValueError):entries(pack(member(kind=bytes([kind]))))
        for value in [pack(member(),member(b"ABC.jsonl")),pack(member())+b"x",pack(member())[:-1],
                      gzip.compress(member()),gzip.compress(bytes(2048)+member()),pack(b"x"+member()[1:])]:
            with self.assertRaises(ValueError):entries(value)

    def test_bounds(self):
        with patch("mira.unified.bounded.LIMIT",1024):
            with self.assertRaises(ValueError):entries(pack(member()))
        for s in (b'{"a":1,"a":2}',b'['*49+b']'*49,b' '*2000001):
            with self.assertRaises(ValueError):list(records(s,0,len(s)))
