# Numerical Root Finder

APPDAET — Group 6 | Progress Report 3

## Project Description

Numerical Root Finder is a Python desktop application that approximates one real root of a polynomial equation using the Bisection Method or Newton-Raphson Method. Bisection is the required core method; Newton-Raphson and support for linear and quadratic equations are additional features.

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

- Python 3.14 (used on the development PC), with Tkinter and pip available.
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

   Optional: create an isolated environment with `python -m venv .venv`, select its interpreter in VS Code, and run the installation command there. If your installation uses a different Python command, use that command consistently.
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

Bisection checks for exact endpoint roots, then requires opposite-sign endpoint values for its standard iteration. An additional same-sign pre-check can detect an exact midpoint or stationary-point root. During Bisection, the algorithm evaluates the midpoint and retains the half-interval that brackets a root. It stops on an exact root, residual at or below tolerance, half-interval width at or below tolerance, or the maximum iteration limit. Reaching the iteration limit without meeting a convergence condition is unsuccessful.

Newton-Raphson evaluates the polynomial and its derivative and updates the estimate using x_next = x - f(x)/f'(x). It stops when the residual meets tolerance, the derivative is zero, or the maximum iteration limit is reached. An unsuccessful estimate is not reported as a verified root in the GUI.

## Acceptance Tests

Use Bisection, cubic degree, tolerance 0.0001, and a maximum of 50 iterations for these examples.

| Test | Equation / input | Bounds | Expected result |
| --- | --- | --- | --- |
| AT-01 | x³ − 8 | [1, 3] | Root 2, residual 0 |
| AT-02 | x³ − 2 | [1, 2] | Root approximately 1.2599, valid stopping reason |
| AT-03 | x³ − 1 | [1, 3] | Root 1, zero iterations |
| AT-04 | x³ − 2 | [2, 3] | Invalid bracket; no root marker |
| AT-05 | Cubic manual entry with a = 0 | [1, 3] | Invalid input |

The five acceptance tests and eight additional system scenarios (including reversed bounds) were demonstrated during local Windows development before the final refinements. Three failure-case checks were repeated after the refinements. A fresh installation and final regression checks are part of the handover.

## Known Limitations

- One real root is returned per calculation; finding every real or complex root is outside the required scope.
- Standard Bisection needs a valid sign-changing bracket unless an exact root is detected. A rejected bracket does not prove that no real root exists.
- The additional repeated-root pre-check is limited by floating-point precision.
- Newton-Raphson depends on the initial guess and may not converge. Its full iteration history is not displayed.
- Very large coefficients, bounds, or iteration limits can cause numerical or performance issues.
- The graph focuses on the selected search region, not necessarily every root of the polynomial.

## Development Status

The PR3 desktop application, numerical methods, results, and graph visualization have been integrated and demonstrated on the development PC. Final regression testing, repository synchronization, independent installation testing, and submission documentation are the remaining handover tasks.
