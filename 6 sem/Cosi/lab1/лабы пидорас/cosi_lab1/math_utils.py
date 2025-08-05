# math_utils.py

PI = 3.14159265358979323846

def next_power_of_2(n):
    """Возвращает ближайшую степень 2, не меньшую n."""
    power = 1
    while power < n:
        power *= 2
    return power

def custom_sin(x):
    # Приведение угла к диапазону [-PI, PI]
    x = x % (2 * PI)
    if x > PI:
        x -= 2 * PI
    result = 0
    term = x
    for i in range(1, 15, 2):
        result += term
        term *= -x * x / ((i + 1) * (i + 2))
    return result

def custom_cos(x):
    x = x % (2 * PI)
    if x > PI:
        x -= 2 * PI
    result = 0
    term = 1
    for i in range(0, 14, 2):
        result += term
        term *= -x * x / ((i + 1) * (i + 2))
    return result

def custom_power(x, n):
    if n == 0:
        return 1
    if isinstance(n, int):
        result = 1
        base = x
        exponent = abs(n)
        while exponent > 0:
            if exponent % 2 == 1:
                result *= base
            base *= base
            exponent //= 2
        return result if n > 0 else 1 / result
    else:
        return custom_exp(n * custom_log(x))

def custom_sqrt(x):
    if x < 0:
        raise ValueError("Невозможно вычислить квадратный корень из отрицательного числа")
    if x == 0:
        return 0
    z = x / 2
    for _ in range(20):
        z_new = 0.5 * (z + x / z)
        if abs(z - z_new) < 1e-15:
            break
        z = z_new
    return z

def custom_log(x):
    if x <= 0:
        raise ValueError("Логарифм определён только для положительных чисел")
    k = 0
    while x >= 2:
        x /= 2
        k += 1
    while x < 0.5:
        x *= 2
        k -= 1
    z = x - 1
    result = 0
    term = z
    for i in range(1, 20):
        result += term / i
        term *= -z
    return k * 0.693147180559945 + result

def custom_log2(x):
    if x <= 0:
        raise ValueError("Логарифм по основанию 2 определён только для положительных чисел")
    ln_x = custom_log(x)
    ln2 = 0.693147180559945
    return ln_x / ln2

def custom_exp(x):
    if x > 20:
        return custom_power(custom_exp(x/2), 2)
    result = 1
    term = 1
    for i in range(1, 40):
        term *= x / i
        result += term
        if abs(term) < 1e-15:
            break
    return result

def custom_complex_abs(real, imag):
    return custom_sqrt(real * real + imag * imag)
