import shlex
import subprocess
import sys
import unittest
from unittest.mock import patch

import orbit


def run(target, drop):
    return {"target": target, "elapsed_s": 0.4,
            "pc": {"drop_mib": drop, "digest": "a" * 64 if target == "pc" else None},
            "laptop": {"digest": "a" * 64 if target == "laptop" else None}}


class Placement(unittest.TestCase):
    def test_policy(self):
        for left in range(5):
            for right in range(5):
                for mac in (None, 0, 1, 2, 3, 4):
                    expected = "Laptop" if mac is not None and mac < left and mac < right else "PC"
                    self.assertEqual(orbit.choose(left, right, mac)[0], expected)

    def test_demo_uses_no_subprocess(self):
        with patch.object(sys, "argv", ["orbit.py", "demo", "3", "2", "1"]), \
             patch("subprocess.Popen", side_effect=AssertionError), patch("builtins.print") as out:
            orbit.main()
            self.assertIn("-> Laptop", out.call_args.args[0])


class Measurement(unittest.TestCase):
    def test_pair_order_and_negative_relief(self):
        records = [run("pc", 20), run("laptop", 50),
                   run("laptop", 5), run("pc", 15)]
        data = orbit.summarize(records)
        self.assertEqual(data["paired_relief_mib"], [-30, 10])
        self.assertEqual(data["median_relief_mib"], -10)

    def test_reject_missing_or_duplicate(self):
        for items in ([], [run("pc", 1)], [run("pc", 1)] * 2):
            with self.assertRaises(ValueError):
                orbit.summarize(items)

    def test_mismatch(self):
        remote = run("laptop", 4)
        remote["laptop"]["digest"] = "f" * 64
        with self.assertRaises(ValueError):
            orbit.summarize([run("pc", 10), remote])

    def test_ssh_no_untrusted_flags(self):
        for alias in ["", "-V", "pc;true", "host name", "user@host"]:
            with self.assertRaises(ValueError):
                orbit.command(alias, "inventory")
        cmd = orbit.command("my-laptop", "inventory")
        self.assertIn("-oStrictHostKeyChecking=yes", cmd)
        self.assertIn("-oBatchMode=yes", cmd)
        self.assertEqual(shlex.split(cmd[-1])[1:], orbit.command(None, "inventory")[1:])

    def test_disconnect_stops_comparison(self):
        with patch("subprocess.check_output", side_effect=subprocess.CalledProcessError(1, "ssh")), \
             patch("orbit.trial") as trial:
            with self.assertRaises(subprocess.CalledProcessError):
                orbit.benchmark("peer", 1, 500000)
            trial.assert_not_called()

    def test_alternating_order_and_warmup(self):
        with patch("orbit.inventory", return_value={"architecture": "x86_64"}), \
             patch("subprocess.check_output", return_value='{"architecture":"aarch64"}'), \
             patch("orbit.trial", side_effect=lambda _, h, *args: run(h, 5)) as t:
            result = orbit.benchmark("peer", 2, 500000)
            self.assertEqual(t.call_count, 6)
            self.assertEqual([r["target"] for r in result["runs"]],
                             ["pc", "laptop", "laptop", "pc"])

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux observer")
    def test_one_host_loopback(self):
        # Test the real protocol without SSH. These numbers are never published.
        if orbit.inventory()["available_mib"] < 900:
            self.skipTest("Insufficient headroom")
        pair = [orbit.trial(None, host, 500000, 1) for host in ("pc", "laptop")]
        orbit.summarize(pair)
        for result in pair:
            self.assertGreater(result["pc"]["samples"], 0)
            self.assertEqual(result[result["target"]]["digest"],
                             "3a9ba0b09631bafacffba77018cc38924b9a2fd3a403d9243f164817a0aef18c")


class Report(unittest.TestCase):
    def test_chart_recalculates_signed_pairs(self):
        from xml.etree import ElementTree
        import chart
        svg = chart.render([run("pc", 40), run("laptop", 10),
                            run("laptop", 35), run("pc", 15)])
        ElementTree.fromstring(svg)
        self.assertIn("Median +5.00 MiB", svg)
        self.assertIn("-20.00 MiB", svg)

    def test_same_architecture_rejected(self):
        info = {"architecture": "x86_64"}
        with patch("orbit.inventory", return_value=info), \
             patch("subprocess.check_output", return_value='{"architecture":"x86_64"}'), \
             self.assertRaises(ValueError):
            orbit.benchmark("peer", 1, 500000)

    def test_not_enough_memory(self):
        import observer
        with patch("observer.snapshot", return_value=(1024, 250, 0)), \
             patch("time.monotonic", side_effect=[0, 0, 1]), patch("time.sleep"), \
             self.assertRaises(RuntimeError):
            observer.observe(True, 500000, 1, "")
