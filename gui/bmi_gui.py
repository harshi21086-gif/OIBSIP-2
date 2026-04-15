#!/usr/bin/env python3
"""
BMI Calculator Pro – Advanced GUI
Uses: customtkinter, matplotlib, json (stdlib)
Install deps:  pip install customtkinter matplotlib
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# ─────────────────────────────────────────────────────────────────
# Config & constants
# ─────────────────────────────────────────────────────────────────
DATA_FILE = Path(__file__).parent / "bmi_data.json"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Palette
BG_DARK   = "#0d1117"
BG_CARD   = "#161b22"
BG_PANEL  = "#1c2128"
BORDER    = "#30363d"
CYAN      = "#58a6ff"
VIOLET    = "#bc8cff"
GREEN     = "#3fb950"
YELLOW    = "#d29922"
ORANGE    = "#db6d28"
RED       = "#f85149"
TEXT_PRI  = "#e6edf3"
TEXT_SEC  = "#8b949e"
TEXT_MUTED= "#484f58"

# WHO categories: (max_bmi, label, color, advice)
CATEGORIES = [
    (18.5,  "Underweight",    CYAN,   "You may be underweight. Consider consulting a dietitian."),
    (25.0,  "Normal Weight",  GREEN,  "Great! You have a healthy BMI. Keep it up!"),
    (30.0,  "Overweight",     YELLOW, "Slightly above healthy. Regular exercise can help."),
    (35.0,  "Obese Class I",  ORANGE, "Obesity Class I – consult a healthcare provider."),
    (40.0,  "Obese Class II", RED,    "Obesity Class II – please seek medical advice."),
    (float("inf"), "Obese Class III", "#b83c3c", "Severe obesity – urgent medical consultation recommended."),
]


def classify(bmi: float):
    for max_val, label, color, advice in CATEGORIES:
        if bmi < max_val:
            return label, color, advice
    return CATEGORIES[-1][1], CATEGORIES[-1][2], CATEGORIES[-1][3]


def calc_bmi(weight_kg: float, height_m: float) -> float:
    return round(weight_kg / (height_m ** 2), 1)


# ─────────────────────────────────────────────────────────────────
# Data layer (JSON)
# ─────────────────────────────────────────────────────────────────
def load_data() -> dict:
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def save_data(data: dict):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ─────────────────────────────────────────────────────────────────
# Reusable widgets
# ─────────────────────────────────────────────────────────────────
class SectionLabel(ctk.CTkLabel):
    def __init__(self, master, text, **kwargs):
        super().__init__(
            master, text=text.upper(),
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=TEXT_SEC, **kwargs
        )


class Divider(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, height=1, fg_color=BORDER, corner_radius=0, **kwargs)


# ─────────────────────────────────────────────────────────────────
# Calculator panel
# ─────────────────────────────────────────────────────────────────
class CalculatorPanel(ctk.CTkFrame):
    def __init__(self, master, on_save, **kwargs):
        super().__init__(master, fg_color=BG_CARD, corner_radius=14, **kwargs)
        self.on_save = on_save
        self._build()

    def _build(self):
        pad = {"padx": 20, "pady": (10, 0)}

        # Title
        ctk.CTkLabel(self, text="BMI Calculator",
                     font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
                     text_color=TEXT_PRI).pack(anchor="w", padx=20, pady=(18, 4))
        ctk.CTkLabel(self, text="Enter your measurements below",
                     font=ctk.CTkFont(size=12), text_color=TEXT_SEC).pack(anchor="w", padx=20, pady=(0, 10))
        Divider(self).pack(fill="x", padx=20)

        # Unit toggle
        unit_frame = ctk.CTkFrame(self, fg_color="transparent")
        unit_frame.pack(fill="x", **pad)
        SectionLabel(unit_frame, "Unit System").pack(anchor="w", pady=(0, 6))
        self.unit_var = ctk.StringVar(value="Metric")
        seg = ctk.CTkSegmentedButton(unit_frame, values=["Metric", "Imperial"],
                                     variable=self.unit_var, command=self._on_unit_change,
                                     font=ctk.CTkFont(size=12, weight="bold"))
        seg.pack(fill="x")

        # Weight
        wf = ctk.CTkFrame(self, fg_color="transparent")
        wf.pack(fill="x", **pad)
        self._weight_label = SectionLabel(wf, "Weight (kg)")
        self._weight_label.pack(anchor="w", pady=(0, 6))
        self.weight_var = ctk.StringVar()
        self.weight_var.trace_add("write", self._live_calc)
        self.weight_entry = ctk.CTkEntry(wf, textvariable=self.weight_var, placeholder_text="e.g. 70",
                                         height=40, font=ctk.CTkFont(size=14))
        self.weight_entry.pack(fill="x")
        self.weight_err = ctk.CTkLabel(wf, text="", font=ctk.CTkFont(size=11), text_color=RED)
        self.weight_err.pack(anchor="w")

        # Height
        hf = ctk.CTkFrame(self, fg_color="transparent")
        hf.pack(fill="x", **pad)
        self._height_label = SectionLabel(hf, "Height (m)")
        self._height_label.pack(anchor="w", pady=(0, 6))
        self.height_var = ctk.StringVar()
        self.height_var.trace_add("write", self._live_calc)
        self.height_entry = ctk.CTkEntry(hf, textvariable=self.height_var, placeholder_text="e.g. 1.75",
                                          height=40, font=ctk.CTkFont(size=14))
        self.height_entry.pack(fill="x")
        self.height_err = ctk.CTkLabel(hf, text="", font=ctk.CTkFont(size=11), text_color=RED)
        self.height_err.pack(anchor="w")

        # Result area
        self.result_frame = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=10)
        self.result_frame.pack(fill="x", padx=20, pady=(14, 0))

        self.bmi_label = ctk.CTkLabel(self.result_frame, text="—",
                                       font=ctk.CTkFont(family="Segoe UI", size=48, weight="bold"),
                                       text_color=CYAN)
        self.bmi_label.pack(pady=(16, 0))

        self.cat_label = ctk.CTkLabel(self.result_frame, text="Enter your data",
                                       font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT_SEC)
        self.cat_label.pack()

        # Progress bar (visual scale)
        bar_frame = ctk.CTkFrame(self.result_frame, fg_color="transparent")
        bar_frame.pack(fill="x", padx=16, pady=(10, 4))
        SectionLabel(bar_frame, "BMI Scale  (10 ──────── 40+)").pack(anchor="w", pady=(0, 4))
        self.bmi_bar = ctk.CTkProgressBar(bar_frame, height=8, corner_radius=4,
                                           progress_color=CYAN, fg_color=BORDER)
        self.bmi_bar.set(0)
        self.bmi_bar.pack(fill="x")

        self.advice_label = ctk.CTkLabel(self.result_frame, text="",
                                          font=ctk.CTkFont(size=11), text_color=TEXT_SEC,
                                          wraplength=320, justify="left")
        self.advice_label.pack(anchor="w", padx=16, pady=(6, 16))

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(14, 20))
        btn_frame.columnconfigure((0, 1), weight=1)

        self.save_btn = ctk.CTkButton(btn_frame, text="💾  Save Record", height=42,
                                       font=ctk.CTkFont(size=13, weight="bold"),
                                       command=self._save, state="disabled",
                                       fg_color=CYAN, hover_color="#4090e0", text_color="#000")
        self.save_btn.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        ctk.CTkButton(btn_frame, text="Clear", height=42,
                      font=ctk.CTkFont(size=13),
                      fg_color=BG_PANEL, hover_color=BORDER, text_color=TEXT_SEC,
                      command=self._clear).grid(row=0, column=1, sticky="ew")

        self._current_bmi = None
        self._current_cat = None

    def _on_unit_change(self, val):
        if val == "Metric":
            self._weight_label.configure(text="WEIGHT (KG)")
            self._height_label.configure(text="HEIGHT (M)")
            self.weight_entry.configure(placeholder_text="e.g. 70")
            self.height_entry.configure(placeholder_text="e.g. 1.75")
        else:
            self._weight_label.configure(text="WEIGHT (LBS)")
            self._height_label.configure(text="HEIGHT (FT.IN)  e.g. 5.9 = 5ft 9in")
            self.weight_entry.configure(placeholder_text="e.g. 154")
            self.height_entry.configure(placeholder_text="e.g. 5.9")
        self._live_calc()

    def _parse_inputs(self):
        """Return (weight_kg, height_m) or raise ValueError with message."""
        w_raw = self.weight_var.get().strip()
        h_raw = self.height_var.get().strip()

        if not w_raw or not h_raw:
            raise ValueError("incomplete")

        try:
            w_raw_f = float(w_raw)
        except ValueError:
            raise ValueError("weight:Invalid weight – use a number.")

        try:
            h_raw_f = float(h_raw)
        except ValueError:
            raise ValueError("height:Invalid height – use a number.")

        unit = self.unit_var.get()
        if unit == "Metric":
            weight_kg = w_raw_f
            height_m  = h_raw_f
            if not (1 <= weight_kg <= 600):
                raise ValueError("weight:Weight must be between 1 and 600 kg.")
            if not (0.5 <= height_m <= 3.0):
                raise ValueError("height:Height must be between 0.50 and 3.00 m.")
        else:  # Imperial
            weight_kg = w_raw_f / 2.20462
            if not (2 <= w_raw_f <= 1322):
                raise ValueError("weight:Weight must be between 2 and 1322 lbs.")
            # height format: feet.inches  (e.g. 5.9 = 5 ft 9 in)
            parts = str(h_raw_f).split(".")
            feet  = int(parts[0])
            inch  = int(parts[1]) if len(parts) > 1 else 0
            if not (1 <= feet <= 9) or inch > 11:
                raise ValueError("height:Enter height as ft.in (e.g. 5.9 for 5ft 9in).")
            height_m = feet * 0.3048 + inch * 0.0254

        return weight_kg, height_m

    def _live_calc(self, *_):
        self.weight_err.configure(text="")
        self.height_err.configure(text="")
        self._current_bmi = None
        self._current_cat = None

        try:
            weight_kg, height_m = self._parse_inputs()
        except ValueError as e:
            msg = str(e)
            if msg == "incomplete":
                self._reset_result()
                return
            if msg.startswith("weight:"):
                self.weight_err.configure(text=msg[7:])
            elif msg.startswith("height:"):
                self.height_err.configure(text=msg[7:])
            self._reset_result()
            return

        bmi = calc_bmi(weight_kg, height_m)
        label, color, advice = classify(bmi)
        self._current_bmi = bmi
        self._current_w   = round(weight_kg, 1)
        self._current_h   = round(height_m, 2)
        self._current_cat = label

        self.bmi_label.configure(text=str(bmi), text_color=color)
        self.cat_label.configure(text=label, text_color=color)
        self.advice_label.configure(text=advice)

        # Scale bar: map bmi 10–40 → 0–1
        progress = max(0.0, min(1.0, (bmi - 10) / 30))
        self.bmi_bar.set(progress)
        self.bmi_bar.configure(progress_color=color)
        self.save_btn.configure(state="normal")

    def _reset_result(self):
        self.bmi_label.configure(text="—", text_color=CYAN)
        self.cat_label.configure(text="Enter your data", text_color=TEXT_SEC)
        self.advice_label.configure(text="")
        self.bmi_bar.set(0)
        self.save_btn.configure(state="disabled")

    def _save(self):
        if self._current_bmi is None:
            return
        self.on_save({
            "date":     datetime.now().isoformat(),
            "bmi":      self._current_bmi,
            "weight":   self._current_w,
            "height":   self._current_h,
            "category": self._current_cat,
        })
        # Flash button
        self.save_btn.configure(text="✅  Saved!", fg_color=GREEN, text_color="#000")
        self.after(1800, lambda: self.save_btn.configure(text="💾  Save Record", fg_color=CYAN, text_color="#000"))

    def _clear(self):
        self.weight_var.set("")
        self.height_var.set("")
        self.weight_err.configure(text="")
        self.height_err.configure(text="")
        self._reset_result()


# ─────────────────────────────────────────────────────────────────
# History tab
# ─────────────────────────────────────────────────────────────────
class HistoryPanel(ctk.CTkFrame):
    def __init__(self, master, on_delete, **kwargs):
        super().__init__(master, fg_color=BG_CARD, corner_radius=14, **kwargs)
        self.on_delete = on_delete
        self._rows = []
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(18, 10))
        ctk.CTkLabel(hdr, text="History",
                     font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
                     text_color=TEXT_PRI).pack(side="left")
        self.count_label = ctk.CTkLabel(hdr, text="0 records",
                                         font=ctk.CTkFont(size=12), text_color=TEXT_SEC)
        self.count_label.pack(side="right")

        Divider(self).pack(fill="x", padx=20)

        # Column headers
        col_frame = ctk.CTkFrame(self, fg_color="transparent")
        col_frame.pack(fill="x", padx=20, pady=(10, 4))
        for txt, w in [("Date", 160), ("Weight", 80), ("Height", 80), ("BMI", 70), ("Category", 130), ("", 40)]:
            ctk.CTkLabel(col_frame, text=txt.upper(),
                         font=ctk.CTkFont(size=10, weight="bold"),
                         text_color=TEXT_MUTED, width=w, anchor="w").pack(side="left")

        Divider(self).pack(fill="x", padx=20)

        # Scrollable rows
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent", height=320)
        self.scroll.pack(fill="both", expand=True, padx=20, pady=(4, 16))

        self.empty_lbl = ctk.CTkLabel(self.scroll, text="No records yet.\nSave a BMI calculation to see it here.",
                                       font=ctk.CTkFont(size=12), text_color=TEXT_MUTED, justify="center")
        self.empty_lbl.pack(pady=40)

    def load(self, records: list):
        for w in self.scroll.winfo_children():
            w.destroy()
        self._rows.clear()

        self.count_label.configure(text=f"{len(records)} record{'s' if len(records)!=1 else ''}")

        if not records:
            self.empty_lbl = ctk.CTkLabel(self.scroll, text="No records yet.\nSave a BMI calculation to see it here.",
                                           font=ctk.CTkFont(size=12), text_color=TEXT_MUTED, justify="center")
            self.empty_lbl.pack(pady=40)
            return

        sorted_recs = sorted(records, key=lambda r: r["date"], reverse=True)
        for idx, rec in enumerate(sorted_recs):
            self._add_row(idx, rec, sorted_recs)

    def _add_row(self, idx, rec, all_sorted):
        _, color, _ = classify(rec["bmi"])
        row = ctk.CTkFrame(self.scroll,
                            fg_color=BG_PANEL if idx % 2 == 0 else "transparent",
                            corner_radius=8)
        row.pack(fill="x", pady=2)

        dt = datetime.fromisoformat(rec["date"])
        date_str = dt.strftime("%d %b %Y  %H:%M")

        for val, w in [
            (date_str,          160),
            (f"{rec['weight']} kg", 80),
            (f"{rec['height']} m",  80),
        ]:
            ctk.CTkLabel(row, text=val, font=ctk.CTkFont(size=12),
                          text_color=TEXT_SEC, width=w, anchor="w").pack(side="left", padx=4, pady=8)

        ctk.CTkLabel(row, text=str(rec["bmi"]),
                      font=ctk.CTkFont(size=13, weight="bold"),
                      text_color=color, width=70, anchor="w").pack(side="left", padx=4)

        ctk.CTkLabel(row, text=rec["category"],
                      font=ctk.CTkFont(size=11),
                      text_color=color, width=130, anchor="w").pack(side="left", padx=4)

        # Find original index in the unsorted records list to delete correctly
        orig_idx_label = ctk.CTkButton(row, text="✕", width=32, height=28,
                                        fg_color="transparent", hover_color=BORDER,
                                        font=ctk.CTkFont(size=12), text_color=TEXT_MUTED,
                                        command=lambda r=rec: self.on_delete(r))
        orig_idx_label.pack(side="left", padx=4)


# ─────────────────────────────────────────────────────────────────
# Trend chart panel
# ─────────────────────────────────────────────────────────────────
class ChartPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=BG_CARD, corner_radius=14, **kwargs)
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="BMI Trend",
                     font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
                     text_color=TEXT_PRI).pack(anchor="w", padx=20, pady=(18, 4))
        Divider(self).pack(fill="x", padx=20, pady=(0, 10))

        self.canvas_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.canvas_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.placeholder = ctk.CTkLabel(
            self.canvas_frame,
            text="📈  Add at least 2 records\nto see your BMI trend chart.",
            font=ctk.CTkFont(size=13), text_color=TEXT_MUTED, justify="center"
        )
        self.placeholder.pack(pady=60)
        self._canvas_widget = None

    def load(self, records: list):
        # Clear previous
        for w in self.canvas_frame.winfo_children():
            w.destroy()
        self._canvas_widget = None

        if len(records) < 2:
            self.placeholder = ctk.CTkLabel(
                self.canvas_frame,
                text="📈  Add at least 2 records\nto see your BMI trend chart.",
                font=ctk.CTkFont(size=13), text_color=TEXT_MUTED, justify="center"
            )
            self.placeholder.pack(pady=60)
            return

        sorted_recs = sorted(records, key=lambda r: r["date"])
        dates = [datetime.fromisoformat(r["date"]) for r in sorted_recs]
        bmis  = [r["bmi"] for r in sorted_recs]
        colors= [classify(b)[1] for b in bmis]

        fig = Figure(figsize=(6, 3.2), dpi=100, facecolor=BG_CARD)
        ax  = fig.add_subplot(111, facecolor=BG_PANEL)

        # WHO threshold lines
        thresholds = [(18.5, CYAN, "Underweight/Normal"),
                      (25.0, GREEN,"Normal/Overweight"),
                      (30.0, YELLOW,"Overweight/Obese I")]
        y_vals = bmis
        y_min = max(10, min(y_vals) - 2)
        y_max = min(50, max(y_vals) + 2)
        for th, col, lbl in thresholds:
            if y_min <= th <= y_max:
                ax.axhline(y=th, color=col, linewidth=0.8, linestyle="--", alpha=0.45)

        # Line + point scatter
        ax.plot(dates, bmis, color=CYAN, linewidth=2, zorder=2,
                solid_capstyle="round", alpha=0.7)
        ax.fill_between(dates, bmis, alpha=0.06, color=CYAN)
        for d, b, c in zip(dates, bmis, colors):
            ax.scatter(d, b, color=c, s=60, zorder=3, edgecolors="#fff", linewidth=0.8)

        ax.set_ylim(y_min, y_max)
        ax.set_xlim(dates[0], dates[-1])
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
        fig.autofmt_xdate()

        for spine in ax.spines.values():
            spine.set_edgecolor(BORDER)
        ax.tick_params(colors=TEXT_MUTED, labelsize=9)
        ax.yaxis.label.set_color(TEXT_MUTED)
        ax.grid(color=BORDER, linewidth=0.5, alpha=0.5)

        # Stat bar
        avg = round(sum(bmis) / len(bmis), 1)
        diff = round(bmis[-1] - bmis[0], 1)
        diff_str = (f"+{diff}" if diff > 0 else str(diff))
        ax.set_title(
            f"Latest: {bmis[-1]}   Avg: {avg}   Change: {diff_str}",
            color=TEXT_SEC, fontsize=10, pad=8
        )

        fig.tight_layout(pad=1.5)
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        self._canvas_widget = canvas.get_tk_widget()
        self._canvas_widget.pack(fill="both", expand=True)


# ─────────────────────────────────────────────────────────────────
# Profile sidebar
# ─────────────────────────────────────────────────────────────────
class ProfileSidebar(ctk.CTkFrame):
    def __init__(self, master, on_select, on_add, on_delete, **kwargs):
        super().__init__(master, fg_color=BG_CARD, corner_radius=14, width=220, **kwargs)
        self.on_select = on_select
        self.on_add    = on_add
        self.on_delete = on_delete
        self.active_id = None
        self._buttons  = {}
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=14, pady=(14, 8))
        ctk.CTkLabel(hdr, text="Profiles",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT_PRI).pack(side="left")
        ctk.CTkButton(hdr, text="＋", width=30, height=28,
                       font=ctk.CTkFont(size=16, weight="bold"),
                       fg_color=CYAN, hover_color="#4090e0", text_color="#000",
                       command=self._open_add_dialog).pack(side="right")

        Divider(self).pack(fill="x", padx=14, pady=(0, 8))
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=8, pady=(0, 12))

        self.no_profiles_lbl = ctk.CTkLabel(
            self.scroll, text="No profiles.\nClick ＋ to add one.",
            font=ctk.CTkFont(size=11), text_color=TEXT_MUTED, justify="center"
        )
        self.no_profiles_lbl.pack(pady=30)

    def _open_add_dialog(self):
        dlg = ctk.CTkInputDialog(text="Enter profile name:", title="New Profile")
        name = dlg.get_input()
        if name:
            self.on_add(name.strip())

    def load(self, profiles: dict, active_id: str):
        self.active_id = active_id
        for w in self.scroll.winfo_children():
            w.destroy()
        self._buttons.clear()

        if not profiles:
            ctk.CTkLabel(self.scroll, text="No profiles.\nClick ＋ to add one.",
                          font=ctk.CTkFont(size=11), text_color=TEXT_MUTED, justify="center").pack(pady=30)
            return

        for pid, prof in profiles.items():
            row = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row.pack(fill="x", pady=2)

            is_active = (pid == active_id)
            btn = ctk.CTkButton(
                row,
                text=f"  {prof['name']}  ({len(prof['records'])})",
                height=36, anchor="w",
                font=ctk.CTkFont(size=12, weight="bold" if is_active else "normal"),
                fg_color=CYAN + "22" if is_active else "transparent",
                hover_color=BG_PANEL,
                text_color=CYAN if is_active else TEXT_SEC,
                border_width=1 if is_active else 0,
                border_color=CYAN if is_active else "transparent",
                command=lambda p=pid: self.on_select(p)
            )
            btn.pack(side="left", fill="x", expand=True)

            ctk.CTkButton(row, text="✕", width=28, height=28,
                           fg_color="transparent", hover_color=BORDER,
                           font=ctk.CTkFont(size=11), text_color=TEXT_MUTED,
                           command=lambda p=pid: self.on_delete(p)).pack(side="right", padx=(4, 0))

            self._buttons[pid] = btn


# ─────────────────────────────────────────────────────────────────
# Main Application Window
# ─────────────────────────────────────────────────────────────────
class BMIApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("BMI Calculator Pro")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(fg_color=BG_DARK)

        self._data: dict = load_data()     # { user_id: { name, records: [] } }
        self._active: str | None = None

        self._build_ui()
        self._refresh_sidebar()

        # Select first profile automatically
        if self._data:
            self._select_profile(next(iter(self._data)))

    # ── Layout ────────────────────────────────────────────────────
    def _build_ui(self):
        # Top bar
        topbar = ctk.CTkFrame(self, fg_color=BG_CARD, height=56, corner_radius=0)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        ctk.CTkLabel(topbar, text="⚖  BMI Calculator Pro",
                     font=ctk.CTkFont(family="Segoe UI", size=17, weight="bold"),
                     text_color=TEXT_PRI).pack(side="left", padx=22, pady=14)
        ctk.CTkLabel(topbar, text="Track · Analyze · Improve",
                     font=ctk.CTkFont(size=11), text_color=TEXT_MUTED).pack(side="left", padx=0)

        # Main content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=16, pady=16)

        # Sidebar
        self.sidebar = ProfileSidebar(content,
                                       on_select=self._select_profile,
                                       on_add=self._add_profile,
                                       on_delete=self._delete_profile)
        self.sidebar.pack(side="left", fill="y", padx=(0, 12))

        # Right pane – tabview
        self.tabs = ctk.CTkTabview(content, fg_color=BG_CARD, corner_radius=14,
                                    segmented_button_fg_color=BG_PANEL,
                                    segmented_button_selected_color=CYAN,
                                    segmented_button_selected_hover_color="#4090e0",
                                    segmented_button_unselected_color="transparent",
                                    segmented_button_unselected_hover_color=BORDER,
                                    text_color=TEXT_PRI,
                                    text_color_disabled=TEXT_MUTED)
        self.tabs.pack(side="left", fill="both", expand=True)

        self.tabs.add("  Calculate  ")
        self.tabs.add("  History  ")
        self.tabs.add("  Trend Chart  ")
        self.tabs.set("  Calculate  ")

        self.calc_panel = CalculatorPanel(self.tabs.tab("  Calculate  "), on_save=self._save_record)
        self.calc_panel.pack(fill="both", expand=True, padx=6, pady=6)

        self.hist_panel = HistoryPanel(self.tabs.tab("  History  "), on_delete=self._delete_record)
        self.hist_panel.pack(fill="both", expand=True, padx=6, pady=6)

        self.chart_panel = ChartPanel(self.tabs.tab("  Trend Chart  "))
        self.chart_panel.pack(fill="both", expand=True, padx=6, pady=6)

    # ── Profile management ─────────────────────────────────────────
    def _add_profile(self, name: str):
        if not name:
            return
        uid = name.lower().replace(" ", "_")
        if uid in self._data:
            self._show_toast(f'Profile "{name}" already exists.')
            return
        self._data[uid] = {"name": name, "records": []}
        save_data(self._data)
        self._refresh_sidebar()
        self._select_profile(uid)

    def _delete_profile(self, uid: str):
        if uid not in self._data:
            return
        del self._data[uid]
        save_data(self._data)
        self._active = None
        if self._data:
            self._select_profile(next(iter(self._data)))
        else:
            self._refresh_sidebar()
            self._clear_panels()

    def _select_profile(self, uid: str):
        self._active = uid
        self._refresh_sidebar()
        self._refresh_panels()

    def _refresh_sidebar(self):
        self.sidebar.load(self._data, self._active)

    # ── Record management ──────────────────────────────────────────
    def _save_record(self, record: dict):
        if not self._active:
            self._show_toast("Please select or create a profile first.")
            return
        self._data[self._active]["records"].append(record)
        save_data(self._data)
        self._refresh_panels()

    def _delete_record(self, record: dict):
        if not self._active:
            return
        records = self._data[self._active]["records"]
        # Match by date (unique enough)
        self._data[self._active]["records"] = [r for r in records if r["date"] != record["date"]]
        save_data(self._data)
        self._refresh_panels()

    # ── Panel refresh ──────────────────────────────────────────────
    def _refresh_panels(self):
        if not self._active or self._active not in self._data:
            self._clear_panels()
            return
        records = self._data[self._active]["records"]
        self.hist_panel.load(records)
        self.chart_panel.load(records)
        self._refresh_sidebar()

    def _clear_panels(self):
        self.hist_panel.load([])
        self.chart_panel.load([])

    # ── Toast notification ─────────────────────────────────────────
    def _show_toast(self, message: str):
        toast = ctk.CTkToplevel(self)
        toast.wm_overrideredirect(True)
        toast.attributes("-topmost", True)
        x = self.winfo_x() + self.winfo_width() // 2 - 160
        y = self.winfo_y() + self.winfo_height() - 80
        toast.geometry(f"320x48+{x}+{y}")
        toast.configure(fg_color=BG_PANEL)
        ctk.CTkLabel(toast, text=message, font=ctk.CTkFont(size=12),
                      text_color=TEXT_SEC).pack(expand=True)
        toast.after(2200, toast.destroy)


# ─────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = BMIApp()
    app.mainloop()
