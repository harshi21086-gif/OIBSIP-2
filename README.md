# ⚖️ BMI Calculator Pro

A dual-tier BMI Calculator built entirely in **Python** — a clean CLI for quick calculations and a full-featured GUI for tracking, history, and trend analysis.

---

## 📁 Project Structure

```
bmi-calculator/
├── cli/
│   └── bmi_cli.py          # Beginner: command-line calculator
├── gui/
│   └── bmi_gui.py          # Advanced: full GUI application
│   └── bmi_data.json       # Auto-created on first save (user data)
├── requirements.txt
└── README.md
```

---

## 🖥️ Beginner — CLI Version

A colorful, interactive command-line BMI calculator.

### Features
- ✅ Prompts for weight (kg) and height (m)
- ✅ Full input validation with helpful error messages
- ✅ WHO-standard BMI categorization (6 tiers)
- ✅ ANSI colored output with a visual BMI bar
- ✅ Loop to calculate again without restarting

### Run

```bash
python cli/bmi_cli.py
```

No dependencies required — pure Python stdlib.

---

## 🚀 Advanced — GUI Version

A polished desktop application with a dark glassmorphic UI.

### Features
- 👤 **Multi-user profiles** — add, switch, and delete profiles
- 📐 **Metric & Imperial** — kg/m or lbs/ft.in unit toggle
- ⚡ **Real-time BMI** — updates as you type with an animated scale bar
- 💾 **Persistent storage** — all records saved to `bmi_data.json`
- 📋 **History table** — sorted records with per-entry delete
- 📈 **Trend chart** — Matplotlib line graph with WHO threshold overlays and stats (Latest, Average, Min, Max, Change)

### Screenshots

| Calculator | History | Trend Chart |
|---|---|---|
| Real-time BMI with scale bar | Sortable records table | Chart.js line graph |

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run

```bash
python gui/bmi_gui.py
```

---

## 📊 BMI Categories (WHO Standard)

| BMI Range   | Category         |
|-------------|------------------|
| < 18.5      | Underweight      |
| 18.5 – 24.9 | Normal Weight    |
| 25.0 – 29.9 | Overweight       |
| 30.0 – 34.9 | Obese Class I    |
| 35.0 – 39.9 | Obese Class II   |
| ≥ 40.0      | Obese Class III  |

> **BMI Formula:** `BMI = weight(kg) / height(m)²`

---

## 🛠️ Requirements

- Python 3.10+
- `customtkinter` ≥ 5.2.0
- `matplotlib` ≥ 3.7.0

---

## 📄 License

MIT — free to use and modify.
