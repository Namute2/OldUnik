# plot_utils.py

import matplotlib.pyplot as plt

def plot_signals(time_points, original_signal, frequencies, amplitude_spectrum_dft, amplitude_spectrum_fft, amplitude_spectrum_modified, real_reconstructed_dft, real_reconstructed_fft):
    plt.figure(figsize=(14, 12))
    
    # Исходный сигнал
    plt.subplot(3, 2, 1)
    plt.plot(time_points, original_signal, 'b-', linewidth=1.5)
    plt.title("Исходный сигнал f(t)")
    plt.xlabel("Время, с")
    plt.ylabel("Амплитуда")
    plt.grid(True)
    
    # Амплитудный спектр после модификации
    plt.subplot(3, 2, 2)
    plt.plot(frequencies, amplitude_spectrum_modified, color='purple', linewidth=1.5)
    plt.title("Амплитудный спектр после модификации")
    plt.xlabel("Частота, Гц")
    plt.ylabel("Амплитуда")
    plt.grid(True)
    
    # Амплитудный спектр (DFT)
    plt.subplot(3, 2, 3)
    plt.plot(frequencies, amplitude_spectrum_dft, 'b-', linewidth=1.5)
    plt.title("Амплитудный спектр (DFT)")
    plt.xlabel("Частота, Гц")
    plt.ylabel("Амплитуда")
    plt.grid(True)
    
    # Амплитудный спектр (FFT)
    plt.subplot(3, 2, 4)
    plt.plot(frequencies, amplitude_spectrum_fft, 'r-', linewidth=1.5)
    plt.title("Амплитудный спектр (FFT)")
    plt.xlabel("Частота, Гц")
    plt.ylabel("Амплитуда")
    plt.grid(True)
    
    # Восстановленный сигнал (IDFT)
    plt.subplot(3, 2, 5)
    plt.plot(time_points, real_reconstructed_dft, 'g-', linewidth=1.5)
    plt.title("Восстановленный сигнал (IDFT)")
    plt.xlabel("Время, с")
    plt.ylabel("Амплитуда")
    plt.grid(True)
    
    # Восстановленный сигнал (IFFT)
    plt.subplot(3, 2, 6)
    plt.plot(time_points, real_reconstructed_fft, 'm-', linewidth=1.5)
    plt.title("Восстановленный сигнал (IFFT)")
    plt.xlabel("Время, с")
    plt.ylabel("Амплитуда")
    plt.grid(True)
    
    plt.tight_layout()
    plt.show()
