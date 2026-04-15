#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BMI Calculator - Command Line Interface
Beginner Tier
"""
import sys
import os

# Enable ANSI colors on Windows
if sys.platform == "win32":
    os.system("")

# ── Color helpers ────────────────────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
RED    = "\033[31m"
YELLOW = "\033[33m"
GREEN  = "\033[32m"
CYAN   = "\033[36m"
MAGENTA= "\033[35m"
BLUE   = "\033[34m"


def color(text: str, clr: str) -> str:
    """Wrap text with ANSI color codes."""
    return f"{clr}{text}{RESET}"


# ── BMI logic ────────────────────────────────────────────────────────────────
BMI_CATEGORIES = [
    (18.5,  "Underweight",   CYAN,    "You may be underweight. Consider consulting a dietitian."),
    (25.0,  "Normal weight", GREEN,   "Great! You have a healthy BMI. Keep it up!"),
    (30.0,  "Overweight",    YELLOW,  "You are slightly overweight. Regular exercise can help."),
    (35.0,  "Obese Class I", YELLOW,  "You are in Obesity Class I. Consult a healthcare provider."),
    (40.0,  "Obese Class II",RED,     "You are in Obesity Class II. Please seek medical advice."),
    (float("inf"), "Obese Class III (Severe)", RED, "Severe obesity. Urgent medical consultation recommended."),
]


def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Return BMI rounded to 2 decimal places."""
    return round(weight_kg / (height_m ** 2), 2)


def classify_bmi(bmi: float) -> tuple[str, str, str]:
    """Return (category_label, color_code, advice_message) for a given BMI."""
    for threshold, label, clr, advice in BMI_CATEGORIES:
        if bmi < threshold:
            return label, clr, advice
    # Fallback (should never reach here)
    return "Unknown", RESET, ""


# ── Input helpers ─────────────────────────────────────────────────────────────
def get_positive_float(prompt: str, min_val: float = 0.0, max_val: float = float("inf")) -> float:
    """Prompt the user until a valid positive float within [min_val, max_val] is entered."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            print(color(f"  ✗ Invalid input '{raw}'. Please enter a numeric value.", RED))
            continue

        if value <= 0:
            print(color(f"  ✗ Value must be greater than 0. Got: {value}", RED))
        elif value < min_val:
            print(color(f"  ✗ Value seems too low (min: {min_val}). Please try again.", RED))
        elif value > max_val:
            print(color(f"  ✗ Value seems too high (max: {max_val}). Please try again.", RED))
        else:
            return value


# ── Display helpers ───────────────────────────────────────────────────────────
def print_banner():
    banner = r"""
  ██████╗ ███╗   ███╗██╗
  ██╔══██╗████╗ ████║██║
  ██████╔╝██╔████╔██║██║
  ██╔══██╗██║╚██╔╝██║██║
  ██████╔╝██║ ╚═╝ ██║██║
  ╚═════╝ ╚═╝     ╚═╝╚═╝
    ██████╗ █████╗ ██╗      ██████╗
   ██╔════╝██╔══██╗██║     ██╔════╝
   ██║     ███████║██║     ██║
   ██║     ██╔══██║██║     ██║
   ╚██████╗██║  ██║███████╗╚██████╗
   ╚═════╝╚═╝  ╚═╝╚══════╝ ╚═════╝
    """
    print(color(banner, CYAN))
    print(color("  Body Mass Index Calculator  v1.0", BOLD))
    print(color("  ─────────────────────────────────────", BLUE))
    print()


def print_result(weight: float, height: float, bmi: float, category: str, clr: str, advice: str):
    bar_max = 50
    # Map BMI to a rough 0–50 scale (0 = BMI 10, 50 = BMI 40+)
    bar_len = max(1, min(bar_max, int((bmi - 10) / 30 * bar_max)))
    filled = "█" * bar_len
    empty  = "░" * (bar_max - bar_len)

    print()
    print(color("  ╔══════════════════════════════╗", BLUE))
    print(color("  ║       YOUR BMI RESULT        ║", BLUE))
    print(color("  ╚══════════════════════════════╝", BLUE))
    print()
    print(f"  {color('Weight :', CYAN)} {weight} kg")
    print(f"  {color('Height :', CYAN)} {height} m")
    print()
    print(f"  {color('BMI    :', BOLD)} {color(str(bmi), clr)} {color('kg/m²', RESET)}")
    print(f"  {color('Status :', BOLD)} {color(category, clr)}")
    print()
    print(f"  [ {color(filled, clr)}{empty} ]")
    print()
    print(f"  {color('💡 ' + advice, clr)}")
    print()
    print(color("  ─────────────────────────────────────", BLUE))
    print()


def print_bmi_scale():
    print(color("  BMI Reference Scale:", BOLD))
    for threshold, label, clr, _ in BMI_CATEGORIES:
        thr_str = f"< {threshold:5.1f}" if threshold != float("inf") else "≥ 40.0 "
        print(f"    {color(thr_str, clr)}  {color(label, clr)}")
    print()


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print_banner()
    print_bmi_scale()

    print(color("  Enter your measurements below:", BOLD))
    print()

    # Weight: 1 – 600 kg (reasonable human range)
    weight = get_positive_float(
        color("  ▶ Weight (kg) : ", CYAN),
        min_val=1.0, max_val=600.0
    )

    # Height: 0.5 – 3.0 m (reasonable human range)
    height = get_positive_float(
        color("  ▶ Height (m)  : ", CYAN),
        min_val=0.5, max_val=3.0
    )

    bmi = calculate_bmi(weight, height)
    category, clr, advice = classify_bmi(bmi)

    print_result(weight, height, bmi, category, clr, advice)

    # Ask to calculate again
    while True:
        again = input(color("  Calculate again? (y/n): ", MAGENTA)).strip().lower()
        if again in ("y", "yes"):
            print()
            weight = get_positive_float(
                color("  ▶ Weight (kg) : ", CYAN),
                min_val=1.0, max_val=600.0
            )
            height = get_positive_float(
                color("  ▶ Height (m)  : ", CYAN),
                min_val=0.5, max_val=3.0
            )
            bmi = calculate_bmi(weight, height)
            category, clr, advice = classify_bmi(bmi)
            print_result(weight, height, bmi, category, clr, advice)
        elif again in ("n", "no"):
            print(color("\n  Thank you for using the BMI Calculator. Stay healthy! 💪\n", GREEN))
            break
        else:
            print(color("  Please enter 'y' or 'n'.", RED))


if __name__ == "__main__":
    main()
