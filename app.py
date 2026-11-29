import tkinter as tk
from tkinter import ttk, font as tkfont
import math

from presets import PRESETS
from bisection import bisection_method
from polynomial import calculate_polynomial
from newton_raphson import newton_raphson_detailed
from visualization import create_graph, clear_graph, plot_polynomial


def main():
    root = tk.Tk()
    root.title("Numerical Root Finder")
    root.geometry("1280x850")
    root.minsize(1050, 760)

    # Larger, consistent fonts for classroom demonstrations.
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont"):
        tkfont.nametofont(name).configure(family="Arial", size=11)

    style = ttk.Style(root)
    style.configure("TLabel", font=("Arial", 11))
    style.configure("TButton", font=("Arial", 11), padding=4)
    style.configure("TCombobox", font=("Arial", 11))
    style.configure("TLabelframe.Label", font=("Arial", 11, "bold"))
    style.configure("Treeview", font=("Arial", 11), rowheight=24)
    style.configure("Treeview.Heading", font=("Arial", 11, "bold"))
    style.configure("Root.TLabel", font=("Arial", 17, "bold"))
    style.configure("ResultStatus.TLabel", font=("Arial", 12, "bold"))
    root.option_add("*TCombobox*Listbox.font", ("Arial", 11))

    title = ttk.Label(
        root,
        text="Numerical Root Finder",
        font=("Arial", 22, "bold")
    )
    title.pack(pady=(8, 3))

    subtitle = ttk.Label(
        root,
        text="Bisection and Newton-Raphson Methods",
        font=("Arial", 12)
    )
    subtitle.pack(pady=(0, 5))

    # Status bar
    status = ttk.Label(
        root,
        text="Ready",
        relief="sunken",
        anchor="w",
        padding=5
    )
    status.pack(fill="x", side="bottom")

    # Main application container
    container = ttk.Frame(root, padding=8)
    container.pack(fill="both", expand=True)

    container.columnconfigure(0, weight=2)
    container.columnconfigure(1, weight=3)
    # Keep the upper panels compact; give spare height to the table.
    container.rowconfigure(0, weight=0)
    container.rowconfigure(1, weight=0)
    container.rowconfigure(2, weight=1)

    # Equation selection
    equation_frame = ttk.LabelFrame(
        container, text="Equation Selection", padding=10
    )
    equation_frame.grid(
        row=0, column=0, sticky="nsew", padx=5, pady=5
    )

    # Calculation settings
    settings_frame = ttk.LabelFrame(
        container, text="Calculation Settings", padding=10
    )
    settings_frame.grid(
        row=1, column=0, sticky="nsew", padx=5, pady=5
    )

    # Graph visualization
    graph_frame = ttk.LabelFrame(
        container, text="Graph Visualization", padding=6
    )
    graph_frame.grid(
        row=0, column=1, sticky="nsew", padx=5, pady=5
    )

    # Embed Matplotlib in the existing graph section.
    axes, graph_canvas = create_graph(graph_frame)

    # Calculation results
    result_frame = ttk.LabelFrame(
        container, text="Calculation Results", padding=8
    )
    result_frame.grid(
        row=1, column=1, sticky="nsew", padx=5, pady=5
    )

    # Iteration table
    iteration_frame = ttk.LabelFrame(
        container, text="Iteration Table", padding=10
    )
    iteration_frame.grid(
        row=2, column=0, columnspan=2,
        sticky="nsew", padx=5, pady=5
    )

    # Equation variables
    method_var = tk.StringVar(value="Bisection Method")
    degree_var = tk.StringVar(value="Cubic")
    preset_var = tk.StringVar(value="x³ - 2")

    coefficient_vars = [
        tk.StringVar() for _ in range(4)
    ]

    lower_var = tk.StringVar(value="1")
    upper_var = tk.StringVar(value="2")

    # Method selection
    ttk.Label(
        equation_frame, text="Method:"
    ).grid(row=0, column=0, sticky="w", pady=5)

    method_box = ttk.Combobox(
        equation_frame,
        textvariable=method_var,
        values=["Bisection Method", "Newton-Raphson Method"],
        font=("Arial", 11),
        state="readonly"
    )
    method_box.grid(row=0, column=1, sticky="ew", pady=5)

    # Equation degree
    ttk.Label(
        equation_frame, text="Degree:"
    ).grid(row=1, column=0, sticky="w", pady=5)

    degree_box = ttk.Combobox(
        equation_frame,
        textvariable=degree_var,
        values=["Linear", "Quadratic", "Cubic"],
        font=("Arial", 11),
        state="readonly"
    )
    degree_box.grid(row=1, column=1, sticky="ew", pady=5)

    # Preset selection
    ttk.Label(
        equation_frame, text="Equation:"
    ).grid(row=2, column=0, sticky="w", pady=5)

    preset_box = ttk.Combobox(
        equation_frame,
        textvariable=preset_var,
        values=list(PRESETS.keys()) + ["Manual Entry"],
        font=("Arial", 11),
        state="readonly"
    )
    preset_box.grid(row=2, column=1, sticky="ew", pady=5)

    equation_frame.columnconfigure(1, weight=1)

    # Coefficient fields
    coefficient_frame = ttk.Frame(equation_frame)
    coefficient_frame.grid(
        row=3, column=0, columnspan=2,
        sticky="ew", pady=10
    )

    coefficient_labels = []
    coefficient_entries = []

    for i, letter in enumerate(["a", "b", "c", "d"]):
        label = ttk.Label(coefficient_frame, text=letter)
        label.grid(row=0, column=i, padx=5)

        entry = ttk.Entry(
            coefficient_frame,
            textvariable=coefficient_vars[i],
            font=("Arial", 11), width=9
        )
        entry.grid(row=1, column=i, padx=5, sticky="ew")

        coefficient_frame.columnconfigure(i, weight=1)
        coefficient_labels.append(label)
        coefficient_entries.append(entry)

    # Automatically load preset coefficients
    def load_preset(event=None):
        selected = preset_var.get()

        if selected in PRESETS and degree_var.get() == "Cubic":
            preset = PRESETS[selected]

            for i, value in enumerate(preset["coefficients"]):
                coefficient_vars[i].set(str(value))
                coefficient_entries[i].configure(state="readonly")

            lower_var.set(str(preset["lower"]))
            upper_var.set(str(preset["upper"]))

        else:
            for entry in coefficient_entries:
                entry.configure(state="normal")

    # Adjust fields according to equation degree
    def update_degree(event=None):
        counts = {
            "Linear": 2,
            "Quadratic": 3,
            "Cubic": 4
        }

        count = counts[degree_var.get()]

        for i in range(4):
            if i < count:
                coefficient_labels[i].grid()
                coefficient_entries[i].grid()
            else:
                coefficient_labels[i].grid_remove()
                coefficient_entries[i].grid_remove()

        preset_var.set("Manual Entry")

        if degree_var.get() == "Cubic":
            preset_box.configure(state="readonly")
        else:
            preset_box.configure(state="disabled")

        load_preset()

        for variable in coefficient_vars:
            variable.set("")

    # Connect dropdowns to functions
    degree_box.bind("<<ComboboxSelected>>", update_degree)
    preset_box.bind("<<ComboboxSelected>>", load_preset)

    # Load the default equation
    load_preset()

    # Calculation settings variables
    tolerance_var = tk.StringVar(value="0.0001")
    max_iter_var = tk.StringVar(value="50")
    guess_var = tk.StringVar(value="1.5")

    settings_frame.columnconfigure(1, weight=1)
    settings_frame.columnconfigure(3, weight=1)

    # Lower bound
    lower_label = ttk.Label(
        settings_frame, text="Lower bound:"
    )
    lower_label.grid(row=0, column=0, padx=5, pady=5)

    lower_entry = ttk.Entry(
        settings_frame, textvariable=lower_var, font=("Arial", 11), width=10
    )
    lower_entry.grid(
        row=0, column=1, sticky="ew", padx=5
    )

    # Upper bound
    upper_label = ttk.Label(
        settings_frame, text="Upper bound:"
    )
    upper_label.grid(row=0, column=2, padx=5, pady=5)

    upper_entry = ttk.Entry(
        settings_frame, textvariable=upper_var, font=("Arial", 11), width=10
    )
    upper_entry.grid(
        row=0, column=3, sticky="ew", padx=5
    )

    # Initial guess for Newton-Raphson
    guess_label = ttk.Label(
        settings_frame, text="Initial guess:"
    )
    guess_label.grid(row=0, column=0, padx=5, pady=5)

    guess_entry = ttk.Entry(
        settings_frame, textvariable=guess_var, font=("Arial", 11), width=10
    )
    guess_entry.grid(
        row=0, column=1, sticky="ew", padx=5
    )

    # Tolerance
    ttk.Label(
        settings_frame, text="Tolerance:"
    ).grid(row=1, column=0, padx=5, pady=5)

    ttk.Entry(
        settings_frame,
        textvariable=tolerance_var,
        font=("Arial", 11), width=10
    ).grid(row=1, column=1, sticky="ew", padx=5)

    # Maximum iterations
    ttk.Label(
        settings_frame, text="Max iterations:"
    ).grid(row=1, column=2, padx=5, pady=5)

    ttk.Entry(
        settings_frame,
        textvariable=max_iter_var,
        font=("Arial", 11), width=10
    ).grid(row=1, column=3, sticky="ew", padx=5)

    # Switch inputs depending on numerical method
    def update_method(event=None):
        if method_var.get() == "Bisection Method":
            guess_label.grid_remove()
            guess_entry.grid_remove()

            lower_label.grid()
            lower_entry.grid()
            upper_label.grid()
            upper_entry.grid()

        else:
            lower_label.grid_remove()
            lower_entry.grid_remove()
            upper_label.grid_remove()
            upper_entry.grid_remove()

            guess_label.grid()
            guess_entry.grid()

   
    # Calculation result variables
    result_vars = {
        "root": tk.StringVar(value="—"),
        "residual": tk.StringVar(value="—"),
        "iterations": tk.StringVar(value="—"),
        "reason": tk.StringVar(value="—"),
        "status": tk.StringVar(value="—")
    }

    result_labels = [
        ("Approximate root:", "root"),
        ("Residual:", "residual"),
        ("Iterations:", "iterations"),
        ("Stopped by:", "reason"),
        ("Status:", "status")
    ]

    result_value_labels = {}
    result_name_labels = {}
    for i, (label, key) in enumerate(result_labels):
        name_label = ttk.Label(result_frame, text=label)
        name_label.grid(row=i, column=0, sticky="nw", pady=1)
        result_name_labels[key] = name_label

        value_label = ttk.Label(
            result_frame,
            textvariable=result_vars[key],
            style=("Root.TLabel" if key == "root" else
                   "ResultStatus.TLabel" if key == "status" else "TLabel"),
            wraplength=360
        )
        value_label.grid(row=i, column=1, sticky="w", padx=10, pady=1)
        result_value_labels[key] = value_label

    def update_result_style(*args):
        value = result_vars["status"].get()
        if value in ("Successful", "Converged"):
            color = "#176b38"
        elif value == "—":
            color = "#444444"
        else:
            color = "#a52a2a"
        result_value_labels["status"].configure(foreground=color)
        result_value_labels["root"].configure(foreground=color)

        # A failed calculation may return an estimate, not an accepted root.
        has_estimate = result_vars["root"].get() != "—"
        failed = value in ("Unsuccessful", "Did not converge")
        result_name_labels["root"].configure(
            text="Last estimate:" if failed and has_estimate else "Approximate root:"
        )

    result_vars["status"].trace_add("write", update_result_style)
    update_result_style()

    result_frame.columnconfigure(1, weight=1)


    # Iteration table
    columns = ("iter", "lower", "upper", "mid", "f_mid")

    iteration_table = ttk.Treeview(
        iteration_frame,
        columns=columns,
        show="headings",
        height=6
    )

    headings = {
        "iter": "Iteration",
        "lower": "Lower Bound",
        "upper": "Upper Bound",
        "mid": "Midpoint",
        "f_mid": "f(Midpoint)"
    }

    for column in columns:
        iteration_table.heading(
            column, text=headings[column]
        )

        iteration_table.column(
            column, width=100, anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        iteration_frame,
        orient="vertical",
        command=iteration_table.yview
    )

    iteration_table.configure(
        yscrollcommand=scrollbar.set
    )

    # Alternate row backgrounds make long iteration histories easier to read.
    iteration_table.tag_configure("even", background="#f1f4f7")
    iteration_table.tag_configure("odd", background="#ffffff")
    scrollbar.pack(side="right", fill="y")
    iteration_table.pack(fill="both", expand=True)

    # Clear previous calculation results
    def clear_results():
        clear_graph(axes, graph_canvas)
        for variable in result_vars.values():
            variable.set("—")

        for item in iteration_table.get_children():
            iteration_table.delete(item)

    # Plotting errors should not erase an otherwise valid calculation.
    def display_graph(coefficients, **settings):
        try:
            plot_polynomial(axes, graph_canvas, coefficients, **settings)
        except (ArithmeticError, ValueError):
            clear_graph(axes, graph_canvas, "Unable to plot these numeric values.")
            status.configure(text="Calculation finished; graph unavailable.")

    def solve():
        clear_results()
        try:
            counts = {
                "Linear": 2,
                "Quadratic": 3,
                "Cubic": 4
            }

            count = counts[degree_var.get()]

            coefficients = [
                float(coefficient_vars[i].get())
                for i in range(count)
            ]

            tolerance = float(tolerance_var.get())
            max_iterations = int(max_iter_var.get())

            # Input validation
            if not all(math.isfinite(c) for c in coefficients):
                raise ValueError("Coefficients must be finite numbers.")

            if coefficients[0] == 0:
                raise ValueError("Leading coefficient cannot be zero.")

            if not math.isfinite(tolerance) or tolerance <= 0:
                raise ValueError("Tolerance must be greater than zero.")

            if max_iterations <= 0:
                raise ValueError("Maximum iterations must be positive.")

            # Bisection Method
            if method_var.get() == "Bisection Method":
                lower = float(lower_var.get())
                upper = float(upper_var.get())

                if not math.isfinite(lower) or not math.isfinite(upper):
                    raise ValueError("Bounds must be finite numbers.")

                if lower >= upper:
                    raise ValueError(
                        "Upper bound must be greater than lower bound."
                    )

                result = bisection_method(
                    coefficients,
                    lower,
                    upper,
                    tolerance,
                    max_iterations
                )

                # Display the returned calculation results.
                root_value = result["root"]
                residual = result["residual"]

                if root_value is not None and (
                    not math.isfinite(root_value)
                    or not math.isfinite(residual)
                ):
                    raise ArithmeticError("Non-finite calculation result.")

                if root_value is not None:
                    result_vars["root"].set(f"{root_value:.10g}")
                    result_vars["residual"].set(f"{residual:.10g}")

                result_vars["iterations"].set(str(result["iterations"]))
                result_vars["reason"].set(result["reason"])
                result_vars["status"].set(
                    "Successful" if result["success"] else "Unsuccessful"
                )

                # Add one table row for each recorded Bisection iteration.
                for step in result["history"]:
                    iteration_table.insert("", "end", values=(
                        step["iter"],
                        f"{step['lower']:.10g}",
                        f"{step['upper']:.10g}",
                        f"{step['mid']:.10g}",
                        f"{step['f_mid']:.10g}"
                    ), tags=("even" if step["iter"] % 2 == 0 else "odd",))

                if result["success"]:
                    status.configure(
                        text=f"Successful | Root: {root_value:.10g}"
                    )
                else:
                    status.configure(text="Unsuccessful. See stopping reason.")

                display_graph(
                    coefficients,
                    root=root_value if result["success"] else None,
                    lower=lower, upper=upper
                )

            # Newton-Raphson Method
            else:
                guess = float(guess_var.get())

                if not math.isfinite(guess):
                    raise ValueError("Initial guess must be finite.")

                root_value, iterations, converged, reason = newton_raphson_detailed(
                    coefficients,
                    guess,
                    tolerance,
                    max_iterations
                )

                # Newton-Raphson returns a tuple, not an iteration table.
                if not math.isfinite(root_value):
                    raise ArithmeticError("Non-finite root estimate.")

                residual = abs(calculate_polynomial(coefficients, root_value))
                if not math.isfinite(residual):
                    raise ArithmeticError("Non-finite residual.")

                result_vars["root"].set(f"{root_value:.10g}")
                result_vars["residual"].set(f"{residual:.10g}")
                result_vars["iterations"].set(str(iterations))

                result_vars["reason"].set(reason)
                if converged:
                    result_vars["status"].set("Converged")
                    status.configure(
                        text=f"Converged | Root: {root_value:.10g}"
                    )
                else:
                    result_vars["status"].set("Did not converge")
                    status.configure(text="Did not converge. Estimate only.")

                display_graph(
                    coefficients,
                    root=root_value if converged else None,
                    guess=guess
                )

        except ValueError as error:
            clear_results()
            result_vars["status"].set("Invalid input")
            result_vars["reason"].set(str(error))
            status.configure(text=f"Input error: {error}")

        except ArithmeticError:
            clear_results()
            result_vars["status"].set("Calculation error")
            result_vars["reason"].set("Numerical overflow or division error.")
            status.configure(text="Calculation error. Check input values.")


    # Reset application inputs
    def clear():
        method_var.set("Bisection Method")
        degree_var.set("Cubic")

        update_degree()

        preset_var.set("x³ - 2")
        tolerance_var.set("0.0001")
        max_iter_var.set("50")
        guess_var.set("1.5")

        load_preset()
        update_method()

        clear_results()
        status.configure(text="Inputs reset.")

    # Solve and Clear buttons
    ttk.Button(
        settings_frame,
        text="Solve",
        command=solve
    ).grid(
        row=2, column=0, columnspan=2,
        sticky="ew", padx=5, pady=10
    )

    ttk.Button(
        settings_frame,
        text="Clear",
        command=clear
    ).grid(
        row=2, column=2, columnspan=2,
        sticky="ew", padx=5, pady=10
    )

    method_box.bind(
        "<<ComboboxSelected>>", update_method
    )

    update_method()

    # Discard results if any input is changed, so old answers are not
    # displayed alongside a different equation or calculation setting.
    def inputs_changed(*args):
        clear_results()
        if method_var.get() == "Bisection Method":
            iteration_frame.configure(text="Iteration Table")
        else:
            iteration_frame.configure(
                text="Iteration Table (Bisection only)"
            )
        status.configure(text="Inputs changed. Click Solve.")

    for variable in [method_var, degree_var, preset_var,
                     lower_var, upper_var, tolerance_var,
                     max_iter_var, guess_var] + coefficient_vars:
        variable.trace_add("write", inputs_changed)

    root.mainloop()


if __name__ == "__main__":
    main()
