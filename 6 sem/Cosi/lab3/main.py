import numpy as np
import matplotlib.pyplot as plt

# ===============================
# 1. Определение исходных параметров и генерация сигнала
# ===============================
N = 64                  # число отсчетов (желательно степень двойки)
t = np.linspace(0, 2*np.pi, N)

# Заданные по варианту коэффициенты:
a1, a2 = 1.0, 0.5           # амплитуды
b1, b2 = 1, 5            # показатели степени
v1, v2 = 1, 4            # частоты
phi0 = -2.5                 # фазовый сдвиг

# Определение систем функций U1(t) и U2(t)
U1 = a1 * (np.sin(v1 * t + phi0) ** b1)
U2 = a2 * (np.cos(v2 * t + phi0) ** b2)

# Сигнал f(t)
f = U1 + U2

# Визуализация исходного сигнала f(t)
plt.figure(figsize=(10, 4))
plt.plot(t, f, label='f(t)')
plt.title('Исходный сигнал f(t)')
plt.xlabel('t')
plt.ylabel('Амплитуда')
plt.legend()
plt.grid(True)
plt.show()

# ===============================
# 2. Наложение шума (f'(t))
# ===============================
# Генерация шума, равномерно распределённого от -1 до 1
noise = np.random.uniform(-1, 1, size=f.shape)
f_noisy = f + noise

plt.figure(figsize=(10, 4))
plt.plot(t, f_noisy, label="f'(t) - зашумленный сигнал")
plt.title("Зашумленный сигнал f'(t)")
plt.xlabel('t')
plt.ylabel('Амплитуда')
plt.legend()
plt.grid(True)
plt.show()

# ===============================
# 3. Реализация дискретного вейвлет-разложения (на основе вейвлета Хаара / Добеши D2)
# ===============================
def dwt_haar(signal):
    """
    Одношаговое вейвлет-преобразование Хаара.
    На входе: одномерный массив signal (длина должна быть чётной).
    Возвращает: аппроксимирующие (approx) и детализирующие (detail) коэффициенты.
    """
    s = np.sqrt(2)
    n = len(signal)
    approx = []
    detail = []
    for i in range(0, n, 2):
        approx.append((signal[i] + signal[i+1]) / s)
        detail.append((signal[i] - signal[i+1]) / s)
    return np.array(approx), np.array(detail)

def idwt_haar(approx, detail):
    """
    Одношаговое обратное вейвлет-преобразование Хаара.
    На входе: аппроксимирующие и детализирующие коэффициенты.
    Возвращает восстановленный сигнал удвоенной длины.
    """
    s = np.sqrt(2)
    n = len(approx)
    signal = np.zeros(2 * n)
    for i in range(n):
        signal[2*i]   = (approx[i] + detail[i]) / s
        signal[2*i+1] = (approx[i] - detail[i]) / s
    return signal

def dwt_multilevel(signal, levels):
    """
    Многоуровневое дискретное вейвлет-разложение.
    Возвращает словарь коэффициентов:
        coeffs['a'] - список аппроксимирующих коэффициентов на каждом уровне,
        coeffs['d'] - список детализирующих коэффициентов на каждом уровне.
    """
    coeffs = {'a': [], 'd': []}
    current = signal.copy()
    for lev in range(levels):
        a, d = dwt_haar(current)
        coeffs['a'].append(a)
        coeffs['d'].append(d)
        current = a  # аппроксимация для следующего уровня
    return coeffs

def idwt_multilevel(coeffs):
    """
    Многоуровневое обратное вейвлет-преобразование.
    Принимает словарь коэффициентов coeffs, полученный dwt_multilevel, и восстанавливает сигнал.
    """
    levels = len(coeffs['d'])
    a = coeffs['a'][-1]  # аппроксимирующие коэффициенты последнего уровня
    # Последовательно выполняем обратное преобразование, идя от последнего уровня к первому:
    for lev in reversed(range(levels)):
        d = coeffs['d'][lev]
        a = idwt_haar(a, d)
    return a

# Выполняем разложение на 3 уровня для зашумленного сигнала
levels = 3
coeffs_noisy = dwt_multilevel(f_noisy, levels)

# Визуализация аппроксимирующей и детализирующих компонент
# В нашей структуре:
#   coeffs_noisy['a'][2] - аппроксимирующие коэффициенты уровня 3,
#   coeffs_noisy['d'][2] - детализирующие коэффициенты уровня 3,
#   coeffs_noisy['d'][1] - детализирующие коэффициенты уровня 2,
#   coeffs_noisy['d'][0] - детализирующие коэффициенты уровня 1.
plt.figure(figsize=(12, 8))

plt.subplot(4, 1, 1)
plt.plot(coeffs_noisy['a'][2], marker='o')
plt.title('Уровень 3 - Аппроксимирующая компонента')
plt.grid(True)

plt.subplot(4, 1, 2)
plt.plot(coeffs_noisy['d'][2], marker='o')
plt.title('Уровень 3 - Детализирующая компонента')
plt.grid(True)

plt.subplot(4, 1, 3)
plt.plot(coeffs_noisy['d'][1], marker='o')
plt.title('Уровень 2 - Детализирующая компонента')
plt.grid(True)

plt.subplot(4, 1, 4)
plt.plot(coeffs_noisy['d'][0], marker='o')
plt.title('Уровень 1 - Детализирующая компонента')
plt.grid(True)

plt.tight_layout()
plt.show()

# ===============================
# 4. Обратное вейвлет-преобразование для зашумленного сигнала (без коррекции коэффициентов)
# ===============================
f_noisy_reconstructed = idwt_multilevel(coeffs_noisy)

plt.figure(figsize=(10, 4))
plt.plot(t, f_noisy, label="Исходный зашумленный сигнал f'(t)")
plt.plot(t, f_noisy_reconstructed, '--', label="Восстановленный сигнал \\hat f'(t)")
plt.title("Сравнение зашумленного сигнала и восстановленного обратным преобразованием")
plt.xlabel('t')
plt.ylabel('Амплитуда')
plt.legend()
plt.grid(True)
plt.show()

# ===============================
# 5. Корректировка детализирующих компонент и восстановление сигнала без шума
#    По варианту: L1C (обнуление компоненты уровня 1) и L3B (уменьшение компоненты уровня 3)
# ===============================
# Создадим копию коэффициентов, чтобы не изменять исходное разложение
coeffs_modified = {
    'a': [a.copy() for a in coeffs_noisy['a']],
    'd': [d.copy() for d in coeffs_noisy['d']]
}

# Корректировка:
# L1C: обнуляем детализирующие коэффициенты уровня 1
coeffs_modified['d'][0] = np.zeros_like(coeffs_modified['d'][0])
# L3B: уменьшаем детализирующие коэффициенты уровня 3 (уменьшение, например, в 2 раза)
coeffs_modified['d'][2] = 0.5 * coeffs_modified['d'][2]
# Уровень 2 оставляем без изменений

# Выполняем обратное преобразование с модифицированными коэффициентами
f_denoised = idwt_multilevel(coeffs_modified)

plt.figure(figsize=(10, 4))
plt.plot(t, f, label="Исходный сигнал f(t)")
plt.plot(t, f_denoised, '--', label="Восстановленный сигнал \\hat f(t) после коррекции")
plt.title("Сравнение исходного сигнала и восстановленного после коррекции")
plt.xlabel('t')
plt.ylabel('Амплитуда')
plt.legend()
plt.grid(True)
plt.show()
