# integration.py

def numerical_integration(func, lower_bound, upper_bound, num_points, *args):
    """
    Численное интегрирование методом трапеций.
    """
    step = (upper_bound - lower_bound) / num_points
    integral_sum = 0
    for i in range(num_points):
        x1 = lower_bound + i * step
        x2 = x1 + step
        y1 = func(x1, *args)
        y2 = func(x2, *args)
        integral_sum += (y1 + y2) * step / 2
    return integral_sum
