from polynomial import calculate_polynomial, calculate_derivative


def newton_raphson_detailed(coefficients, initial_guess, tolerance, max_iterations):
    """Return the estimate, iteration count, convergence flag and stopping reason."""
    x = initial_guess

    for iteration in range(1, max_iterations + 1):
        fx = calculate_polynomial(coefficients, x)

        if abs(fx) <= tolerance:
            return x, iteration, True, "Residual tolerance met"

        derivative = calculate_derivative(coefficients, x)

        if derivative == 0:
            return x, iteration, False, "Zero derivative encountered"

        new_x = x - (fx / derivative)

        if abs(calculate_polynomial(coefficients, new_x)) <= tolerance:
            return new_x, iteration, True, "Residual tolerance met"

        x = new_x

    return x, max_iterations, False, "Maximum iterations reached"


def newton_raphson(coefficients, initial_guess, tolerance, max_iterations):
    """Preserve the original three-value return used by main.py."""
    x, iterations, converged, reason = newton_raphson_detailed(
        coefficients, initial_guess, tolerance, max_iterations
    )
    return x, iterations, converged
