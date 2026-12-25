#!/usr/bin/python3
# -*- coding: utf-8 -*-
# ******************************************************************************
# TAL-NoiseMaker (Noize Mak3r) Workstation Touch Widget for Zynthian (V5 800x480)
# Built on zyngui.zynthian_widget_touch.ZynthianTouchWidget
#
# 6 workstation sections + automatic More fallback + Chorus I/II LED pills:
#   Osc | Filter | Env | LFO | FX | Perf  (+ More)   [CH1][CH2]
# ******************************************************************************

import math
import re

from zyngui.zynthian_widget_touch import (
    TouchSection,
    TouchSubpage,
    ZynthianTouchWidget,
    mix_hex,
    set_zctrl_norm,
    zctrl_norm,
)

MULTI_INSTANCE = True

SECTION_ACCENTS = {
    "Osc":    "#ff6b6b",
    "Filter": "#ff922b",
    "Env":    "#51cf66",
    "LFO":    "#cc5de8",
    "FX":     "#4dabf7",
    "Perf":   "#ffd43b",
    "More":   "#8b98a8",
}


def _norm_key(name):
    return re.sub(r"[^a-z0-9]+", "_", str(name or "").strip().lower()).strip("_")


class zynthian_widget_noize_mak3r(ZynthianTouchWidget):
    """TAL-NoiseMaker workstation widget built on ZynthianTouchWidget."""

    MULTI_INSTANCE = True
    SHOW_ENCODER_BADGES = False
    SLIDER_CAP_STYLE = "rect"
    short_bold_cuias = ("arrow_up", "arrow_down")

    def __init__(self, parent):
        super().__init__(parent)
        self._ctrl_by_sym = {}
        self._ctrl_by_norm = {}
        self._drag_kind = None
        self._drag_payload = None
        self.pal.update({
            "bg": "#14171d",
            "panel": "#1f2530",
            "panel_hi": "#2b3342",
            "bevel": "#3e485c",
            "lcd": "#0c1016",
            "border": "#343e50",
            "border_hi": "#5a6882",
            "cap": "#3c4658",
            "cap_hi": "#9caac0",
            "grid": "#1e2530",
            "track": "#13171e",
            "accent": SECTION_ACCENTS["Osc"],
            "text": "#eef3fa",
            "text_sub": "#c0cad8",
            "dim": "#8593a8",
        })
        try:
            self.widget_canvas.configure(bg=self.pal["bg"])
        except Exception:
            pass

    def font(self, size, bold=False):
        return self.fit_font("", 0, size, bold=bold)

    def on_processor_changed(self, processor):
        self._ctrl_by_sym = {}
        self._ctrl_by_norm = {}
        if not processor:
            return
        cdict = getattr(processor, "controllers_dict", None) or {}
        for sym, z in cdict.items():
            if z is None:
                continue
            self._ctrl_by_sym[sym] = z
            for raw in (sym, getattr(z, "symbol", None), getattr(z, "name", None), getattr(z, "short_name", None)):
                if raw:
                    nk = _norm_key(raw)
                    if nk:
                        self._ctrl_by_norm.setdefault(nk, z)

    def _get(self, key):
        if not self.processor:
            return None
        z = self._ctrl_by_sym.get(key)
        if z is not None:
            return z
        return self._ctrl_by_norm.get(_norm_key(key))

    def _norm(self, key, default=0.0):
        z = self._get(key)
        return zctrl_norm(z) if z is not None else default

    def _sub(self, title, keys):
        ctrls = [self._get(k) for k in keys if self._get(k) is not None]
        return TouchSubpage(title, ctrls[:4]) if ctrls else None

    def build_sections(self):
        if not self._ctrl_by_sym and self.processor:
            self.on_processor_changed(self.processor)

        sections = []
        spec_list = [
            ("Osc", [
                ("Levels", ["osc1volume", "osc2volume", "osc3volume", "osc1pw"]),
                ("Tune",   ["osc1tune", "osc2tune", "osc1finetune", "osc2finetune"]),
                ("FM/RM",  ["osc2fm", "ringmodulation", "detune", "oscbitcrusher"]),
                ("Waves",  ["osc1waveform", "osc2waveform", "oscsync", "osc1phase"]),
                ("Phase",  ["osc2phase", "osc1phase", "oscsync", "detune"]),
            ]),
            ("Filter", [
                ("Core",   ["cutoff", "resonance", "filterdrive", "filtercontour"]),
                ("Type",   ["filtertype", "keyfollow", "highpass", "volume"]),
            ]),
            ("Env", [
                ("Amp",    ["ampattack", "ampdecay", "ampsustain", "amprelease"]),
                ("Filter", ["filterattack", "filterdecay", "filtersustain", "filterrelease"]),
                ("FreeAD", ["freeadattack", "freeaddecay", "freeadamount", "freeaddestination"]),
                ("EnvEd",  ["envelopeeditordest1", "envelopeeditorspeed", "envelopeeditoramount", "envelopeoneshot"]),
                ("EnvEd2", ["envelopefixtempo", "envelopeoneshot", "envelopeeditorspeed", "envelopeeditoramount"]),
            ]),
            ("LFO", [
                ("LFO 1",  ["lfo1rate", "lfo1amount", "lfo1phase", "lfo1destination"]),
                ("L1 Opt", ["lfo1waveform", "lfo1sync", "lfo1keytrigger", "lfo1rate"]),
                ("LFO 2",  ["lfo2rate", "lfo2amount", "lfo2phase", "lfo2destination"]),
                ("L2 Opt", ["lfo2waveform", "lfo2sync", "lfo2keytrigger", "lfo2rate"]),
            ]),
            ("FX", [
                ("Reverb", ["reverbwet", "reverbdecay", "reverbpredelay", "reverbhighcut"]),
                ("Delay",  ["delaywet", "delaytime", "delayfeedback", "delayhighshelf"]),
                ("DlySync",["delaysync", "delayfactorl", "delayfactorr", "delaylowshelf"]),
                ("Tone",   ["delaylowshelf", "reverblowcut", "chorus1enable", "chorus2enable"]),
            ]),
            ("Perf", [
                ("Master", ["volume", "portamento", "portamentomode", "oscmastertune"]),
                ("Vel",    ["velocityvolume", "velocitycontour", "velocitycutoff", "vintagenoise"]),
                ("Voice",  ["pitchwheelpitch", "pitchwheelcutoff", "voices", "transpose"]),
            ]),
        ]

        for sec_title, subs in spec_list:
            sp_list = [sp for t, ks in subs if (sp := self._sub(t, ks)) is not None]
            if sp_list:
                sections.append(TouchSection(sec_title, SECTION_ACCENTS[sec_title], sp_list))

        if not sections and self._ctrl_by_sym:
            all_c = list(self._ctrl_by_sym.values())[:12]
            sections.append(TouchSection("Main", SECTION_ACCENTS["Osc"], [TouchSubpage("Main", all_c[:4])]))
        return sections

    def state_snapshot(self):
        sec_idx = self.active_section_idx
        sub_idx = self.active_subpage_idx
        watched = []
        if 0 <= sec_idx < len(self._sections):
            sec = self._sections[sec_idx]
            if 0 <= sub_idx < len(sec.subpages):
                for z in sec.subpages[sub_idx].controls:
                    watched.append((getattr(z, "symbol", ""), round(zctrl_norm(z), 4)))
        for k in ("cutoff", "resonance", "chorus1enable", "chorus2enable"):
            z = self._get(k)
            if z is not None:
                watched.append((k, round(zctrl_norm(z), 4)))
        return (sec_idx, sub_idx, self.width, self.height, tuple(watched))

    def draw_custom_body(self, rx0, ry0, rx1, ry1):
        c = self.widget_canvas
        if not self._sections or self.active_section_idx >= len(self._sections):
            return
        section = self._sections[self.active_section_idx]
        if not section.subpages or self.active_subpage_idx >= len(section.subpages):
            return
        subpage = section.subpages[self.active_subpage_idx]
        w, h = rx1 - rx0, ry1 - ry0
        if w < 90 or h < 70:
            return

        accent = section.accent or self.pal["accent"]
        pad = max(4, int(min(w, h) * 0.02))
        body_y0 = ry0 + pad

        # Subpage bar + CH1 / CH2 Juno Chorus LED pills on right
        sb_h = max(22, min(26, int(h * 0.09)))
        ch_w = 44
        right_x = rx1 - pad
        ch2 = self._get("chorus2enable")
        if ch2 is not None:
            self.draw_led_pill(right_x - ch_w, body_y0, right_x, body_y0 + sb_h, "CH2", zctrl_norm(ch2) >= 0.5, "#4dabf7", "toggle", ch2)
            right_x -= ch_w + 4
        ch1 = self._get("chorus1enable")
        if ch1 is not None:
            self.draw_led_pill(right_x - ch_w, body_y0, right_x, body_y0 + sb_h, "CH1", zctrl_norm(ch1) >= 0.5, "#38d9a9", "toggle", ch1)
            right_x -= ch_w + 6

        if len(section.subpages) > 1 and right_x - (rx0 + pad) > 60:
            self.draw_subpage_bar(rx0 + pad, body_y0, right_x, body_y0 + sb_h)
        body_y0 += sb_h + pad

        body_h = ry1 - pad - body_y0
        if body_h < 48:
            return
        viz_h = max(52, int(body_h * 0.46))
        vx0, vy0, vx1, vy1 = rx0 + pad, body_y0, rx1 - pad, body_y0 + viz_h
        self.draw_rounded_rect(vx0, vy0, vx1, vy1, radius=8, fill=self.pal["lcd"], outline=self.pal["border"])

        st = section.title
        if st == "Filter":
            self._draw_filter_graph(c, vx0 + 8, vy0 + 6, vx1 - 8, vy1 - 6, accent)
        elif st == "Env":
            self._draw_env_graph(c, vx0 + 8, vy0 + 6, vx1 - 8, vy1 - 6, subpage.title, accent)
        elif st == "FX":
            self._draw_fx_ir(c, vx0 + 8, vy0 + 6, vx1 - 8, vy1 - 6, accent)
        else:
            self._draw_wave_scope(c, vx0 + 8, vy0 + 6, vx1 - 8, vy1 - 6, st, subpage.title, accent)

        cy0, cy1 = vy1 + pad, ry1 - pad
        if cy1 - cy0 >= 32 and subpage.controls:
            self.draw_control_grid(rx0 + pad, cy0, rx1 - pad, cy1, zctrls=subpage.controls, accent=accent)

    def _draw_filter_graph(self, c, x0, y0, x1, y1, accent):
        w, h = x1 - x0, y1 - y0
        c.create_line(x0, y0 + h * 0.54, x1, y0 + h * 0.54, fill=self.pal["grid"], width=1)
        cut = self._norm("cutoff", 0.65)
        res = self._norm("resonance", 0.25)
        pts = []
        for i in range(41):
            t = i / 40.0
            slope = 1.0 / (1.0 + math.exp((t - cut) * 14.0))
            peak = res * 0.65 * math.exp(-((t - cut) / 0.065) ** 2)
            pts.extend([x0 + t * w, y1 - 4 - max(0.04, min(1.0, slope * 0.68 + peak)) * (h - 10)])
        c.create_line(*pts, fill=accent, width=2, smooth=True)
        hx, hy = x0 + cut * w, y1 - 4 - min(1.0, 0.34 + res * 0.62) * (h - 10)
        c.create_oval(hx - 6, hy - 6, hx + 6, hy + 6, fill=accent, outline="#ffffff", width=1)
        self.add_hitbox(x0, y0, x1, y1, "nm_flt_xy", (x0, y0, x1, y1))
        c.create_text(x0 + 4, y0 + 2, text="Noize Mak3r Filter (Cutoff × Resonance)", anchor="nw", fill=self.pal["dim"], font=self.font(9, bold=True))

    def _draw_env_graph(self, c, x0, y0, x1, y1, sub_title, accent):
        w, h = x1 - x0, y1 - y0
        pref = "filter" if sub_title == "Filter" else "amp"
        a, d, s, r = self._norm(f"{pref}attack", 0.08), self._norm(f"{pref}decay", 0.3), self._norm(f"{pref}sustain", 0.7), self._norm(f"{pref}release", 0.25)
        xa = x0 + w * (0.04 + a * 0.26)
        xd = xa + w * (0.06 + d * 0.28)
        xs = xd + w * 0.18
        xr = min(x1 - 4, xs + w * (0.06 + r * 0.22))
        yt, yb = y0 + 14, y1 - 4
        ys = yb - s * (yb - yt)
        pts = [x0 + 4, yb, xa, yt, xd, ys, xs, ys, xr, yb]
        c.create_polygon(*pts, fill=mix_hex(self.pal["lcd"], accent, 0.28), outline="")
        c.create_line(*pts, fill=accent, width=2)
        c.create_text(x0 + 4, y0 + 2, text=f"Noize Mak3r · {sub_title} Envelope", anchor="nw", fill=self.pal["dim"], font=self.font(9, bold=True))

    def _draw_fx_ir(self, c, x0, y0, x1, y1, accent):
        w, h = x1 - x0, y1 - y0
        dec = 0.2 + self._norm("reverbdecay", 0.5) * 0.75
        pts = [x0, y1 - 4]
        for i in range(37):
            t = i / 36.0
            pts.extend([x0 + t * w, y1 - 4 - math.exp(-t / max(0.1, dec)) * (h - 14)])
        pts.extend([x1, y1 - 4])
        c.create_polygon(*pts, fill=mix_hex(self.pal["lcd"], accent, 0.28), outline="")
        c.create_line(*pts[2:-2], fill=accent, width=2, smooth=True)
        c.create_text(x0 + 4, y0 + 2, text="Reverb / Delay Tail", anchor="nw", fill=self.pal["dim"], font=self.font(9, bold=True))

    def _draw_wave_scope(self, c, x0, y0, x1, y1, sec_title, sub_title, accent):
        w, h = x1 - x0, y1 - y0
        mid_y = y0 + h * 0.52
        c.create_line(x0, mid_y, x1, mid_y, fill=self.pal["grid"], width=1)
        pw = self._norm("osc1pw", 0.5)
        pts = []
        for i in range(49):
            t = i / 48.0
            ph = (t * 2.0) % 1.0
            y = 0.7 if ph < max(0.1, min(0.9, pw)) else -0.7
            pts.extend([x0 + t * w, mid_y - y * (h * 0.36)])
        c.create_line(*pts, fill=accent, width=2)
        c.create_text(x0 + 4, y0 + 2, text=f"Noize Mak3r · {sec_title}: {sub_title}", anchor="nw", fill=self.pal["dim"], font=self.font(9, bold=True))

    def on_custom_press(self, kind, payload, event):
        if kind == "nm_flt_xy":
            self._drag_kind = kind
            self._drag_payload = payload
            self._apply_flt_xy(payload, event.x, event.y)
            return True
        return False

    def on_custom_drag(self, event):
        if self._drag_kind == "nm_flt_xy" and self._drag_payload is not None:
            self._apply_flt_xy(self._drag_payload, event.x, event.y)
            return True
        return False

    def on_custom_release(self, event):
        self._drag_kind = None
        self._drag_payload = None
        return False

    def _apply_flt_xy(self, payload, x, y):
        x0, y0, x1, y1 = payload
        nx = max(0.0, min(1.0, (x - x0) / max(1.0, x1 - x0)))
        ny = max(0.0, min(1.0, 1.0 - (y - y0) / max(1.0, y1 - y0)))
        zc = self._get("cutoff")
        zr = self._get("resonance")
        if zc is not None:
            set_zctrl_norm(zc, nx)
        if zr is not None:
            set_zctrl_norm(zr, ny)
