from polynomial import calculate_polynomial, calculate_derivative


def newton_raphson_with_history(coefficients, initial_guess, tolerance, max_iterations):
    """Return the estimate, count, convergence, reason, and recorded iteration steps."""
    x = initial_guess
    history = []

    for iteration in range(1, max_iterations + 1):
        fx = calculate_polynomial(coefficients, x)

        # Record every attempted iteration, even if no Newton update is needed.
        row = {"iter": iteration, "x": x, "fx": fx,
               "derivative": None, "next_x": None}
        history.append(row)

        if abs(fx) <= tolerance:
            return x, iteration, True, "Residual tolerance met", history

        derivative = calculate_derivative(coefficients, x)
        row["derivative"] = derivative

        if derivative == 0:
            return x, iteration, False, "Zero derivative encountered", history

        new_x = x - (fx / derivative)
        row["next_x"] = new_x

        if abs(calculate_polynomial(coefficients, new_x)) <= tolerance:
            return new_x, iteration, True, "Residual tolerance met", history

        x = new_x

    return x, max_iterations, False, "Maximum iterations reached", history


def newton_raphson_detailed(coefficients, initial_guess, tolerance, max_iterations):
    """Preserve the original four-value return used by the desktop app."""
    return newton_raphson_with_history(
        coefficients, initial_guess, tolerance, max_iterations
    )[:4]


def newton_raphson(coefficients, initial_guess, tolerance, max_iterations):
    """Preserve the original three-value return used by main.py."""
    x, iterations, converged, reason = newton_raphson_detailed(
        coefficients, initial_guess, tolerance, max_iterations
    )
    return x, iterations, converged
