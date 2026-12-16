import tempfile
import unittest

from driver.device_health import DeviceUnavailable, wait_for_device
from driver.resource_lease import ResourceLease


class ResourceTests(unittest.TestCase):
    def test_exclusion_and_release(self):
        with tempfile.TemporaryDirectory() as root:
            a, b = ResourceLease(root), ResourceLease(root)
            try:
                self.assertTrue(a.acquire("device:a"))
                self.assertFalse(b.acquire("device:a"))
                a.close()
                self.assertTrue(b.acquire("device:a"))
            finally:
                a.close()
                b.close()

    def test_distinct_ports(self):
        with tempfile.TemporaryDirectory() as root:
            a, b = ResourceLease(root), ResourceLease(root)
            try:
                x = a.reserve({"a": "one"}, {"system_port": 8200}, lambda p: True)
                y = b.reserve({"b": "two"}, {"system_port": 8200}, lambda p: True)
                self.assertNotEqual(x["a"], y["b"])
            finally:
                a.close()
                b.close()

    def test_health(self):
        wait_for_device("a", lambda: ["a"], timeout=0)
        with self.assertRaises(DeviceUnavailable):
            wait_for_device("a", lambda: [], timeout=0)
