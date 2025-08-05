import matplotlib.pyplot as plt
from scipy.io import wavfile
import numpy as np  # Used only for WAV file compatibility

# Manually defined constants
pi = 3.141592653589793

# Parameters
a1 = 1
a2 = 0.5
b1 = 1
b2 = 5
v1 = 1
v2 = 4
phi0 = -2.5
D = 64
d = 56
Delta_t = (2 * pi) / d
N_float = D / Delta_t
N = int(N_float) + (1 if N_float > int(N_float) else 0)
TSTART = 0.0
fs = int(round(1 / Delta_t))

# Signal functions with custom sine and cosine
def modulo_2pi(x):
    pi2 = 2 * pi
    quotient = x // pi2
    return x - quotient * pi2

def custom_sin(x):
    x = modulo_2pi(x)
    term = x
    sum_sin = term
    n = 1
    while True:
        term *= -x * x / ((2 * n) * (2 * n + 1))
        sum_sin += term
        if abs(term) < 1e-10:
            break
        n += 1
    return sum_sin

def custom_cos(x):
    x = modulo_2pi(x)
    term = 1.0
    sum_cos = term
    n = 1
    while True:
        term *= -x * x / ((2 * n - 1) * (2 * n))
        sum_cos += term
        if abs(term) < 1e-10:
            break
        n += 1
    return sum_cos

def xFunc(t):
    return a1 * (custom_sin(v1 * t + phi0)) ** b1

def yFunc(t):
    return a2 * (custom_cos(v2 * t + phi0)) ** b2

# File writing functions
def writeDatFile(filename, tData, valData1, valData2=None):
    with open(filename, 'w') as f:
        if valData2 is None:
            for t, v1 in zip(tData, valData1):
                f.write(f"{t}\t{v1}\n")
        else:
            for t, v1, v2 in zip(tData, valData1, valData2):
                f.write(f"{t}\t{v1}\t{v2}\n")

def writeWavFile(filename, signal, sampleRate):
    maxAbs = max(abs(val) for val in signal)
    if maxAbs > 1e-9:
        norm = 0.9 / maxAbs
        signal = [val * norm for val in signal]
    else:
        signal = signal[:]
    pcm = [int(val * 32767) for val in signal]
    pcm = [max(min(v, 32767), -32768) for v in pcm]
    wavfile.write(filename, sampleRate, np.array(pcm, dtype=np.int16))

# Convolution and correlation functions
def convolution(x, y):
    N = len(x)
    z = [0.0] * (2 * N - 1)
    for n in range(2 * N - 1):
        k_min = max(0, n - N + 1)
        k_max = min(n + 1, N)
        for k in range(k_min, k_max):
            z[n] += x[k] * y[n - k]
    return z

def correlation(x, y):
    N = len(x)
    r = [0.0] * (2 * N - 1)
    for t in range(-(N - 1), N):
        sum_val = 0.0
        for k in range(max(0, -t), min(N, N - t)):
            sum_val += x[k] * y[k + t]
        r[t + N - 1] = sum_val
    return r

# FFT functions
def next_pow2_exponent(n):
    if n <= 0:
        return 0
    exponent = 0
    while (1 << exponent) < n:
        exponent += 1
    return exponent

def fftDIF(x):
    N = len(x)
    if N <= 1:
        return x
    out = x[:]
    log2n = next_pow2_exponent(N)
    for stage in range(log2n):
        step = N >> stage
        halfStep = step >> 1
        for k in range(0, N, step):
            for j in range(halfStep):
                a = out[k + j]
                b = out[k + j + halfStep]
                out[k + j] = a + b
                angle = -2.0 * pi * j / step
                twiddle = complex(custom_cos(angle), custom_sin(angle))
                out[k + j + halfStep] = (a - b) * twiddle
    def bitReverse(i, log2n):
        n = 0
        for _ in range(log2n):
            n <<= 1
            n |= (i & 1)
            i >>= 1
        return n
    result = [0] * N
    for i in range(N):
        j = bitReverse(i, log2n)
        result[j] = out[i]
    return result

def ifftDIF(X):
    N = len(X)
    x = [complex(v.real, -v.imag) for v in X]
    x = fftDIF(x)
    return [complex(v.real, -v.imag) / N for v in x]

def convFFT(x, y):
    N = len(x)
    Nz = 2 * N - 1
    sizePadded = 1 << next_pow2_exponent(Nz)
    Xc = x + [0.0] * (sizePadded - N)
    Yc = y + [0.0] * (sizePadded - N)
    Xc = fftDIF([complex(v, 0) for v in Xc])
    Yc = fftDIF([complex(v, 0) for v in Yc])
    Zc = [Xc[i] * Yc[i] for i in range(sizePadded)]
    z = ifftDIF(Zc)
    return [v.real for v in z][:Nz]

def corrFFT(x, y):
    # Вычисляем свёртку x с перевёрнутым y
    result = convFFT(x, y[::-1])
    # Переворачиваем результат, чтобы он соответствовал порядку прямой корреляции
    return result[::-1]

# Main logic
def main():
    timeVals = [TSTART + i * Delta_t for i in range(N)]
    xSignal = [xFunc(t) for t in timeVals]
    ySignal = [yFunc(t) for t in timeVals]
    print(f"Signals x(t), y(t) have been generated on [{TSTART}, {D}]")
    writeDatFile("исходные_сигналы.dat", timeVals, xSignal, ySignal)
    print("исходные_сигналы.dat готов")

    plt.figure(figsize=(12, 6))
    plt.plot(timeVals, xSignal, label='x(t) = 1.0 * sin^3(2t + 2.1)', color='blue', linewidth=1.0)
    plt.plot(timeVals, ySignal, label='y(t) = 2.0 * cos(4t + 2.1)', color='red', linewidth=1.0)
    plt.title('Сигналы x(t) и y(t)')
    plt.xlabel('t')
    plt.ylabel('Амплитуда')
    plt.grid(True)
    plt.legend()
    plt.savefig('графики_исходных_сигналов.png')
    plt.close()

    z1 = convolution(xSignal, ySignal)
    tZ1 = [TSTART + i * Delta_t for i in range(len(z1))]
    writeDatFile("свертка_прямая.dat", tZ1, z1)
    print("свертка_прямая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tZ1, z1, linewidth=1.0)
    plt.xlabel('t')
    plt.ylabel('Амплитуда')
    plt.title('Прямая свёртка')
    plt.grid(True)
    plt.savefig('график_прямой_свертки.png')
    plt.close()

    writeWavFile("звук_прямой_свертки.wav", z1, fs)
    print("звук_прямой_свертки.wav готов")

    r1 = correlation(xSignal, ySignal)
    tR1 = [TSTART + i * Delta_t - (N - 1) * Delta_t for i in range(len(r1))]
    writeDatFile("корреляция_прямая.dat", tR1, r1)
    print("корреляция_прямая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tR1, r1, linewidth=1.0)
    plt.xlabel('τ')
    plt.ylabel('Амплитуда')
    plt.title('Прямая корреляция')
    plt.grid(True)
    plt.savefig('график_прямой_корреляции.png')
    plt.close()

    z2 = convFFT(xSignal, ySignal)
    tZ2 = [TSTART + i * Delta_t for i in range(len(z2))]
    writeDatFile("свертка_быстрая.dat", tZ2, z2)
    print("свертка_быстрая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tZ2, z2, linewidth=1.0)
    plt.xlabel('t')
    plt.ylabel('Амплитуда')
    plt.title('Быстрая свёртка (БПФ)')
    plt.grid(True)
    plt.savefig('график_быстрой_свертки.png')
    plt.close()

    writeWavFile("звук_быстрой_свертки.wav", z2, fs)
    print("звук_быстрой_свертки.wav готов")

    r2 = corrFFT(xSignal, ySignal)
    tR2 = [TSTART + i * Delta_t - (N - 1) * Delta_t for i in range(len(r2))]
    writeDatFile("корреляция_быстрая.dat", tR2, r2)
    print("корреляция_быстрая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tR2, r2, linewidth=1.0)
    plt.xlabel('τ')
    plt.ylabel('Амплитуда')
    plt.title('Быстрая корреляция (БПФ)')
    plt.grid(True)
    plt.savefig('график_быстрой_корреляции.png')
    plt.close()

    zx = convolution(xSignal, xSignal)
    tZx = [TSTART + i * Delta_t for i in range(len(zx))]
    writeDatFile("свертка_x_x_прямая.dat", tZx, zx)
    print("свертка_x_x_прямая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tZx, zx, linewidth=1.0)
    plt.xlabel('t')
    plt.ylabel('Амплитуда')
    plt.title('Прямая свёртка (x(t) * x(t))')
    plt.grid(True)
    plt.savefig('график_свертки_x_x_прямой.png')
    plt.close()

    rx = correlation(xSignal, xSignal)
    tRx = [TSTART + i * Delta_t - (N - 1) * Delta_t for i in range(len(rx))]
    writeDatFile("корреляция_x_x_прямая.dat", tRx, rx)
    print("корреляция_x_x_прямая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tRx, rx, linewidth=1.0)
    plt.xlabel('τ')
    plt.ylabel('Амплитуда')
    plt.title('Прямая корреляция (x(t), x(t))')
    plt.grid(True)
    plt.savefig('график_корреляции_x_x_прямой.png')
    plt.close()

    zx_fft = convFFT(xSignal, xSignal)
    tZx_fft = [TSTART + i * Delta_t for i in range(len(zx_fft))]
    writeDatFile("свертка_x_x_быстрая.dat", tZx_fft, zx_fft)
    print("свертка_x_x_быстрая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tZx_fft, zx_fft, linewidth=1.0)
    plt.xlabel('t')
    plt.ylabel('Амплитуда')
    plt.title('Быстрая свёртка (x(t) * x(t))')
    plt.grid(True)
    plt.savefig('график_свертки_x_x_быстрой.png')
    plt.close()

    rx_fft = corrFFT(xSignal, xSignal)
    tRx_fft = [TSTART + i * Delta_t - (N - 1) * Delta_t for i in range(len(rx_fft))]
    writeDatFile("корреляция_x_x_быстрая.dat", tRx_fft, rx_fft)
    print("корреляция_x_x_быстрая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tRx_fft, rx_fft, linewidth=1.0)
    plt.xlabel('τ')
    plt.ylabel('Амплитуда')
    plt.title('Быстрая корреляция (x(t), x(t))')
    plt.grid(True)
    plt.savefig('график_корреляции_x_x_быстрой.png')
    plt.close()

    zy = convolution(ySignal, ySignal)
    tZy = [TSTART + i * Delta_t for i in range(len(zy))]
    writeDatFile("свертка_y_y_прямая.dat", tZy, zy)
    print("свертка_y_y_прямая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tZy, zy, linewidth=1.0)
    plt.xlabel('t')
    plt.ylabel('Амплитуда')
    plt.title('Прямая свёртка (y(t) * y(t))')
    plt.grid(True)
    plt.savefig('график_свертки_y_y_прямой.png')
    plt.close()

    ry = correlation(ySignal, ySignal)
    tRy = [TSTART + i * Delta_t - (N - 1) * Delta_t for i in range(len(ry))]
    writeDatFile("корреляция_y_y_прямая.dat", tRy, ry)
    print("корреляция_y_y_прямая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tRy, ry, linewidth=1.0)
    plt.xlabel('τ')
    plt.ylabel('Амплитуда')
    plt.title('Прямая корреляция (y(t), y(t))')
    plt.grid(True)
    plt.savefig('график_корреляции_y_y_прямой.png')
    plt.close()

    zy_fft = convFFT(ySignal, ySignal)
    tZy_fft = [TSTART + i * Delta_t for i in range(len(zy_fft))]
    writeDatFile("свертка_y_y_быстрая.dat", tZy_fft, zy_fft)
    print("свертка_y_y_быстрая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tZy_fft, zy_fft, linewidth=1.0)
    plt.xlabel('t')
    plt.ylabel('Амплитуда')
    plt.title('Быстрая свёртка (y(t) * y(t))')
    plt.grid(True)
    plt.savefig('график_свертки_y_y_быстрой.png')
    plt.close()

    ry_fft = corrFFT(ySignal, ySignal)
    tRy_fft = [TSTART + i * Delta_t - (N - 1) * Delta_t for i in range(len(ry_fft))]
    writeDatFile("корреляция_y_y_быстрая.dat", tRy_fft, ry_fft)
    print("корреляция_y_y_быстрая.dat готов")

    plt.figure(figsize=(12, 4))
    plt.plot(tRy_fft, ry_fft, linewidth=1.0)
    plt.xlabel('τ')
    plt.ylabel('Амплитуда')
    plt.title('Быстрая корреляция (y(t), y(t))')
    plt.grid(True)
    plt.savefig('график_корреляции_y_y_быстрой.png')
    plt.close()

if __name__ == "__main__":
    main()