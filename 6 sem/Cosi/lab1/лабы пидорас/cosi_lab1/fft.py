# fft.py

from math_utils import custom_cos, custom_sin, custom_log2

def compute_dft(signal):
    """
    Вычисление дискретного преобразования Фурье (DFT)
    """
    n = len(signal)
    result = [0j] * n
    for k in range(n):
        for t in range(n):
            angle = -2 * 3.14159265358979323846 * k * t / n
            result[k] += signal[t] * complex(custom_cos(angle), custom_sin(angle))
    return result

def compute_fft_dif(signal):
    """
    Быстрое преобразование Фурье (FFT) методом DIF (decimation-in-frequency)
    """
    n = len(signal)
    if n <= 1:
        return signal
    if n & (n - 1) != 0:
        raise ValueError("Размер входных данных должен быть степенью 2")
    if n == 2:
        return [signal[0] + signal[1], signal[0] - signal[1]]
    
    x = list(signal)
    log2n = int(custom_log2(n))
    for stage in range(log2n):
        m = 1 << stage  # 2^stage
        butterfly_size = m * 2
        wm = complex(custom_cos(-3.14159265358979323846 / m), custom_sin(-3.14159265358979323846 / m))
        for k in range(0, n, butterfly_size):
            w = complex(1, 0)
            for j in range(m):
                t_val = x[k + j]
                u = x[k + j + m]
                x[k + j] = t_val + u
                x[k + j + m] = (t_val - u) * w
                w = complex(w.real * wm.real - w.imag * wm.imag,
                            w.real * wm.imag + w.imag * wm.real)
    # Битовая перестановка
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            x[i], x[j] = x[j], x[i]
    return x

def compute_ifft(spectrum):
    """
    Обратное быстрое преобразование Фурье (IFFT)
    """
    n = len(spectrum)
    conjugated = [complex(coef.real, -coef.imag) for coef in spectrum]
    result = compute_fft_dif(conjugated)
    return [complex(coef.real / n, coef.imag / n) for coef in result]

def compute_idft(spectrum):
    """
    Обратное дискретное преобразование Фурье (IDFT)
    """
    n = len(spectrum)
    result = [0j] * n
    for t in range(n):
        for k in range(n):
            angle = 2 * 3.14159265358979323846 * k * t / n
            result[t] += spectrum[k] * complex(custom_cos(angle), custom_sin(angle))
        result[t] /= n
    return result

def measure_fft_efficiency(num_points):
    """
    Анализ эффективности FFT по сравнению с DFT
    """
    operations_dft = num_points ** 2
    operations_fft = num_points * custom_log2(num_points)
    theoretical_speedup = operations_dft / operations_fft
    test_signal = [i for i in range(num_points)]
    import time
    start_time = time.time()
    compute_dft(test_signal)
    dft_time = time.time() - start_time
    start_time = time.time()
    compute_fft_dif(test_signal)
    fft_time = time.time() - start_time
    print(f"📊 Анализ эффективности для {num_points} точек:")
    print(f"🔸 DFT: {operations_dft:.0f} операций")
    print(f"🔸 FFT: {operations_fft:.0f} операций")
    print(f"🔸 Теоретическое ускорение: {theoretical_speedup:.2f}x")
    print(f"⏱️ Время DFT: {dft_time:.6f} сек")
    print(f"⏱️ Время FFT: {fft_time:.6f} сек")
    print(f"🚀 Практическое ускорение: {dft_time/fft_time if fft_time > 0 else 'N/A'}x")
    print(f"⏳ Экономия времени: {dft_time - fft_time:.6f} сек")
