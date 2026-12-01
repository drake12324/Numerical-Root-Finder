# Numerical Root Finder

APPDAET — Group 6 | Progress Report 3

## Project Description

Numerical Root Finder is a Python desktop application that approximates one real root of a polynomial equation. The Bisection Method is the required core method and is implemented using student-written logic. Newton-Raphson and support for linear and quadratic equations are additional features.

## Features

- Graphical interface using Tkinter.
- Three built-in cubic equations: x³ − 8, x³ − 2, and x³ − 1.
- Manual entry of linear, quadratic, and cubic coefficients.
- Adjustable bounds or initial guess, tolerance, and maximum iterations.
- Student-written Bisection and Newton-Raphson algorithms.
- Bisection iteration table showing iteration number, bounds, midpoint, and function value.
- Result display with root or last estimate, residual, iteration count, stopping reason, and status.
- Polynomial graph showing the selected equation, relevant bounds or initial guess, and a marker for a successful root estimate.
- Input validation, endpoint checks, and additional exact repeated-root detection.

## Requirements

- Python 3.14 was used on the Windows development PC. The application was also independently tested with Python 3.12.3 on Ubuntu 24.04.
- Tkinter and pip available.
- Matplotlib and NumPy (see `requirements.txt`).
- A desktop environment for the GUI. VS Code is optional.

## Installation (Windows)

1. Download or clone the repository from https://github.com/drake12324/Numerical-Root-Finder.
2. Extract the ZIP if applicable. Open the folder containing `app.py` in VS Code or a terminal.
3. Verify that Python and Tkinter work:

   ```powershell
   python --version
   python -m tkinter
   ```

   Close the Tkinter test window before continuing.

4. Install the required packages using the same Python interpreter that will run the program:

   ```powershell
   python -m pip install -r requirements.txt
   ```

   Optional: create an isolated environment with `python -m venv .venv`, select its interpreter in VS Code, and run the installation command there.

5. Verify the dependencies:

   ```powershell
   python -c "import tkinter, matplotlib, numpy; print('Ready')"
   ```

## How to Run

Launch the graphical application:

```powershell
python app.py
```

Launch the original console application:

```powershell
python main.py
```

In VS Code, open the appropriate file and select Run Python File. Run these commands from the folder containing the source files.

## Application Workflow

1. Select Bisection or Newton-Raphson and the equation degree.
2. Select a cubic preset or enter coefficients manually.
3. Enter the required calculation settings.
4. Click Solve to display the result and graph. For Bisection, inspect the iteration table.
5. Click Clear to restore the default cubic example and reset previous results.

## Program Structure

| File | Purpose |
| --- | --- |
| `app.py` | GUI controls, validation, integration, and result display |
| `main.py` | Original console interface |
| `bisection.py` | Bisection algorithm, iteration history, and exact-root pre-checks |
| `newton_raphson.py` | Newton-Raphson algorithm and detailed stopping reasons, with a console-compatible wrapper |
| `polynomial.py` | Polynomial and derivative evaluation |
| `presets.py` | Built-in cubic equations and starting bounds |
| `visualization.py` | Matplotlib graph, equation title, and root visualization |
| `requirements.txt` | External Python dependencies |
| `docs/` | Project documentation |
| `tests/` | Testing resources |

## Numerical Methods and Stopping Rules

Bisection checks for exact endpoint roots, then requires opposite-sign endpoint values for its standard iteration. An additional same-sign pre-check can detect an exact midpoint or stationary-point root.

During Bisection, the algorithm evaluates the midpoint and retains the half-interval that brackets a root. It stops on an exact root, residual at or below tolerance, half-interval width at or below tolerance, or the maximum iteration limit. Reaching the iteration limit without meeting a convergence condition is unsuccessful.

Newton-Raphson evaluates the polynomial and its derivative and updates the estimate using:

`x_next = x - f(x)/f'(x)`

It stops when the residual meets tolerance, the derivative is zero, or the maximum iteration limit is reached. An unsuccessful estimate is not reported as a verified root in the GUI.

## Testing Environment and Results

The System Testing and Acceptance-Test Report records an independent test run using the GUI's `solve()` routine and the same result fields, status bar, and iteration table used by the application.

| Item | Test environment |
| --- | --- |
| Operating system | Ubuntu 24.04 |
| Display | Headless virtual display, 1280 × 900 |
| Python | 3.12.3 |
| Matplotlib | 3.11.2 |
| NumPy | 2.5.4 |

The test run used a test hook to replace `mainloop()`, set the same input fields a user would fill in, call the application's `solve()` routine, inspect the displayed results, and capture screenshots.

This was an independent platform test; it does not replace the clean Windows installation check listed under Development Status.

**Result: 16 of 16 tests passed, with no failed tests.**

## Acceptance Tests

Use Bisection, cubic degree, tolerance `0.0001`, and a maximum of `50` iterations for these examples.

| Test | Equation / input | Bounds | Actual result | Verdict |
| --- | --- | --- | --- | --- |
| AT-01 | x³ − 8 | [1, 3] | Root = 2, residual = 0, 1 iteration | Pass |
| AT-02 | x³ − 2 | [1, 2] | Root ≈ 1.25994873, residual ≈ 0.0001318234, 14 iterations; half-interval tolerance met | Pass |
| AT-03 | x³ − 1 | [1, 3] | Lower endpoint root = 1, 0 iterations | Pass |
| AT-04 | x³ − 2 | [2, 3] | Invalid bracket rejected; no root accepted or marked | Pass |
| AT-05 | Manual cubic with a = 0 | [1, 3] | Invalid leading coefficient rejected | Pass |

**AT-02 note:** The residual is slightly above `0.0001`, but the result is correctly marked successful because the half-interval width met the selected tolerance stopping rule.

## Additional System Tests

| Test | Scenario | Expected / observed behavior | Verdict |
| --- | --- | --- | --- |
| ST-06 | Reversed Bisection bounds | Rejects the input and does not display a root | Pass |
| ST-07 | Newton-Raphson normal convergence | Converges for x³ − 2 from initial guess 1.5 | Pass |
| ST-08 | Newton-Raphson zero derivative | Stops safely at a zero derivative and does not mark an unverified root | Pass |
| ST-09 | Quadratic with Bisection | Solves x² − 4 over [0, 5] | Pass |
| ST-10 | Linear with Bisection | Solves 2x − 6 over [0, 10] | Pass |
| ST-11 | Repeated root without sign change | Detects the exact repeated root of x² − 2x + 1 over [0, 2] during the pre-check | Pass |
| ST-12 | Maximum iteration limit | Stops unsuccessfully after 3 iterations and labels the value as a last estimate | Pass |
| ST-13 | Invalid tolerance | Rejects tolerance = 0 | Pass |
| ST-14 | Non-numeric coefficient | Rejects a non-numeric coefficient as invalid input | Pass |
| ST-15 | Newton-Raphson with manual cubic | Converges for x³ − 6x² + 11x − 6 from initial guess 0.5 | Pass |
| ST-16 | Clear button | Resets inputs and clears the displayed results | Pass |

The acceptance and system test results above are documented in the Progress Report 3 System Testing and Acceptance-Test Report.

## Known Limitations

- One real root is returned per calculation; finding every real or complex root is outside the required scope.
- Standard Bisection needs a valid sign-changing bracket unless an exact root is detected. A rejected bracket does not prove that no real root exists.
- The additional repeated-root pre-check is limited by floating-point precision.
- Newton-Raphson depends on the initial guess and may not converge. Its full iteration history is not displayed.
- Very large coefficients, bounds, or iteration limits can cause numerical or performance issues.
- The graph focuses on the selected search region, not necessarily every root of the polynomial.

## Development Status

The PR3 desktop application, numerical methods, results, and graph visualization have been integrated and demonstrated on the Windows development PC. An independent Ubuntu 24.04 test run recorded 16 passing acceptance and system tests. A clean Windows installation and final regression check on that setup remain to be completed.
