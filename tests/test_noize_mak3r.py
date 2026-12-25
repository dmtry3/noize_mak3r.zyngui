"""Headless tests for noize_mak3r.zyngui.lv2."""

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "noize_mak3r.zyngui.lv2"
ZYNTHIAN_UI_DIR = Path(os.environ.get("ZYNTHIAN_UI_DIR", str(ROOT.parent / "zynthian-ui")))
WIDGET_CHECK_PATH = Path("/home/demetry/.gemini/config/skills/zynthian-lv2-plugin/scripts/widget_check.py")
SAMPLE_SYMS = ['volume', 'filtertype', 'cutoff', 'resonance', 'keyfollow', 'filtercontour', 'filterattack', 'filterdecay', 'filtersustain', 'filterrelease', 'ampattack', 'ampdecay', 'ampsustain', 'amprelease', 'osc1volume', 'osc2volume', 'osc3volume', 'oscmastertune', 'osc1tune', 'osc2tune', 'osc1finetune', 'osc2finetune', 'osc1waveform', 'osc2waveform']


def _load():
    spec_t = importlib.util.spec_from_file_location("zynthian_ui_test_touch", ZYNTHIAN_UI_DIR / "tests" / "test_widget_touch.py")
    tmod = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(tmod)
    touch_mod = tmod._install_fake_tk_and_base()
    spec_w = importlib.util.spec_from_file_location("zynthian_widget_noize_mak3r", BUNDLE / "zynthian_widget_noize_mak3r.py")
    wmod = importlib.util.module_from_spec(spec_w)
    spec_w.loader.exec_module(wmod)
    return tmod, touch_mod, wmod


class WidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmod, cls.touch_mod, cls.wmod = _load()

    def test_lifecycle_navigation_and_idle_redraw(self):
        cls = self.wmod.zynthian_widget_noize_mak3r
        self.assertTrue(issubclass(cls, self.touch_mod.ZynthianTouchWidget))
        self.assertEqual(cls.short_bold_cuias, ("arrow_up", "arrow_down"))
        cdict = {s: self.tmod.FakeZCtrl(s, value=0.5) for s in SAMPLE_SYMS}
        raw = {f"Raw {i//4+1}": list(cdict.values())[i:i+4] for i in range(0, len(cdict), 4)}
        proc = self.tmod.FakeProcessor(cdict, raw)
        ctrl = self.tmod.FakeControlView(proc)
        w = cls(ctrl)
        w.width, w.height = 640, 400
        w.set_processor(proc)
        w.show()
        w.redraw()
        before = len(w.widget_canvas.items)
        w.redraw()
        self.assertEqual(len(w.widget_canvas.items), before)
        self.assertFalse(w.cuia_arrow_left())
        self.assertFalse(w.cuia_arrow_right())
        w.hide()
        self.assertTrue(proc.ctrl_screens_dict)

    def test_widget_check(self):
        if not WIDGET_CHECK_PATH.is_file():
            self.skipTest("widget_check.py not found")
        res = subprocess.run(
            [sys.executable, str(WIDGET_CHECK_PATH), str(BUNDLE / "zynthian_widget_noize_mak3r.py"),
             "--fixture", str(ROOT / "tests" / "widget_check_touch_fixture.py")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)


if __name__ == "__main__":
    unittest.main()
