import math
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from polynomial import calculate_polynomial


def create_graph(parent):
    """Embed one reusable Matplotlib graph inside a Tkinter frame."""
    figure = Figure(figsize=(5, 2.25), dpi=100, layout="constrained")
    axes = figure.add_subplot(111)
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.get_tk_widget().pack(fill="both", expand=True)
    clear_graph(axes, canvas)
    return axes, canvas


def clear_graph(axes, canvas, message="Click Solve to display the graph."):
    axes.clear()
    axes.set_axis_off()
    axes.text(0.5, 0.5, message, ha="center", va="center",
              transform=axes.transAxes, wrap=True)
    canvas.draw_idle()


def equation_title(coefficients):
    """Build a readable equation from the actual selected coefficients."""
    terms = []
    degree = len(coefficients) - 1
    for index, coefficient in enumerate(coefficients):
        if coefficient == 0:
            continue
        power = degree - index
        magnitude = abs(coefficient)
        number = format(magnitude, ".10g")
        if power == 0:
            term = number
        else:
            term = ("" if magnitude == 1 else number) + "x"
            if power == 2:
                term += "²"
            elif power == 3:
                term += "³"
        if not terms:
            terms.append(("−" if coefficient < 0 else "") + term)
        else:
            terms.append((" − " if coefficient < 0 else " + ") + term)
    return "f(x) = " + ("".join(terms) or "0")


def plot_polynomial(axes, canvas, coefficients, root=None,
                    lower=None, upper=None, guess=None):
    """Plot the selected polynomial and a successful root, if available."""
    # For Bisection, show the starting interval with extra space.
    # For Newton-Raphson, show the initial guess and root (if found).
    if lower is not None and upper is not None:
        left, right = lower, upper
        padding = (right - left) * 0.2
    else:
        points = [guess if guess is not None else 0.0]
        if root is not None:
            points.append(root)
        left, right = min(points), max(points)
        padding = max(1.0, (right - left) * 0.3)

    left -= padding
    right += padding
    if not (math.isfinite(left) and math.isfinite(right) and left < right):
        raise ValueError("Graph range is too large or too narrow.")

    x_values = np.linspace(left, right, 500)
    with np.errstate(over="ignore", invalid="ignore"):
        y_values = calculate_polynomial(coefficients, x_values)
    if not np.all(np.isfinite(x_values)) or not np.all(np.isfinite(y_values)):
        raise ValueError("Graph values exceed the supported numeric range.")

    axes.clear()
    axes.set_axis_on()
    axes.plot(x_values, y_values, color="tab:blue", label="f(x)")
    axes.axhline(0, color="black", linewidth=0.8)
    axes.axvline(0, color="black", linewidth=0.8)

    if lower is not None and upper is not None:
        axes.axvline(lower, color="tab:orange", linestyle="--", label="Lower bound")
        axes.axvline(upper, color="tab:purple", linestyle="--", label="Upper bound")
    elif guess is not None:
        axes.axvline(guess, color="tab:orange", linestyle="--", label="Initial guess")

    if root is not None:
        # Mark the actual point on the curve, not a fabricated exact zero.
        y_root = calculate_polynomial(coefficients, root)
        axes.scatter([root], [y_root], color="tab:green", zorder=5,
                     label=f"Root ≈ {root:.8g}")
        axes.plot([root, root], [0, y_root], color="tab:green", linestyle=":")

    axes.set_xlim(left, right)
    axes.set_title(equation_title(coefficients), fontsize=12, fontweight="bold")
    axes.set_xlabel("x", fontsize=11)
    axes.set_ylabel("f(x)", fontsize=11)
    axes.tick_params(labelsize=10)
    axes.grid(True, alpha=0.25)
    axes.legend(loc="best", fontsize=9)
    canvas.draw_idle()
