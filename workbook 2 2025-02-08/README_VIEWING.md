# How to view Workbook 2 with readable math

- **GitHub / VS Code:** The markdown file `DSP_Workbook.md` uses `$...$` and `$$...$$` for math. On **GitHub** and in **VS Code** (with a math-capable markdown preview), equations will render with proper symbols.

- **HTML (best for reading and PDF):** Open `DSP_Workbook.html` in a web browser. Math is rendered with MathJax. To get a **PDF**: open the HTML in the browser, then **Ctrl+P** → **Save as PDF**.

- **Code:** Run `pip install -r requirements_workbook.txt` then `python workbook_code_exercises.py`. This workbook uses **scipy** for the Welch PSD in Topic 1.4.

- **Pushing to Git:** Commit and push the whole `workbook 2 2025-02-08` folder. The exercises in this workbook are **different** from Workbook 1 (peak frequencies, τ from measured null, multi-τ plot, L/R noise simulation; omni vs boom scenarios, naming scheme, −3 dB angle, front-to-back ratio; attack/release perception, time-to-−40 dB, exponential attack, pluck vs pad; pumping, 90% settling time, AGC with hold, burst demo).
