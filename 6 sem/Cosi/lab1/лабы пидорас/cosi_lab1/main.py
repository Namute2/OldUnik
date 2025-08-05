# main.py
import time
from math_utils import PI, next_power_of_2

from signal_gen import combined_signal, product_of_components

from integration import numerical_integration
from fft import compute_dft, compute_fft_dif, compute_idft, compute_ifft, measure_fft_efficiency
from io_utils import save_wave_file
from plot_utils import plot_signals


# Параметры варианта A1B2V5:
# A1: a1 = 0.5, a2 = 1.0
# B2: b1 = 1, b2 = 5
# V5: v1 = 4, v2 = 1
AMPLITUDE_1 = 0.5  
POWER_1 = 1      
FREQ_1 = 4       

AMPLITUDE_2 = 1.0  
POWER_2 = 5     
FREQ_2 = 1       

PHASE_SHIFT = -4.7  
DURATION = 75        # длительность сигнала в секундах
POINTS_PER_PERIOD = 128  # число точек на каждые 2π секунд

# Общее число точек для сигнала:
TOTAL_POINTS = next_power_of_2(int(POINTS_PER_PERIOD * (DURATION / (2 * PI))))

# Параметры модификации спектра:
ATTENUATION_FACTOR = 0.5  
CUTOFF_FREQUENCY = 1.0    

EPSILON = 1e-15



def calculate_frequencies(num_points, duration):
    sample_rate = num_points / duration
    return [i * sample_rate / num_points for i in range(num_points // 2)]

def calculate_amplitude_spectrum(spectrum):
    from math_utils import custom_complex_abs
    return [custom_complex_abs(coef.real, coef.imag) for coef in spectrum]

def main():
    print("🔬 Анализ и обработка сигналов с использованием преобразования Фурье 🔬")
    print("=" * 80)
    
    # Генерация временных отсчётов от 0 до DURATION
    time_points = [i * DURATION / TOTAL_POINTS for i in range(TOTAL_POINTS)]
    
    # Генерация исходного сигнала f(t)
    original_signal = [combined_signal(t, AMPLITUDE_1, POWER_1, FREQ_1,
                                         AMPLITUDE_2, POWER_2, FREQ_2, PHASE_SHIFT)
                       for t in time_points]
    
    # Проверка ортогональности на интервале [φ₀, φ₀+2π] с POINTS_PER_PERIOD точками
    orthogonality_check = numerical_integration(
        product_of_components,
        PHASE_SHIFT,
        PHASE_SHIFT + 2 * PI,
        POINTS_PER_PERIOD,
        AMPLITUDE_1, POWER_1, FREQ_1,
        AMPLITUDE_2, POWER_2, FREQ_2,
        PHASE_SHIFT
    )
    
    print(f"📐 Результат интегрирования произведения компонент: {orthogonality_check}")
    if abs(orthogonality_check) < EPSILON:
        print(f"✅ Компоненты ортогональны с точностью до {EPSILON}")
    else:
        print(f"❌ Компоненты не ортогональны (разница: {abs(orthogonality_check)})")
    
    print("\n" + "=" * 80)
    
    # Анализ эффективности FFT
    measure_fft_efficiency(TOTAL_POINTS)
    
    print("\n" + "=" * 80)
    
    # Вычисление DFT и FFT исходного сигнала
    start_time = time.time()
    spectrum_dft = compute_dft(original_signal)
    dft_time = time.time() - start_time
    
    start_time = time.time()
    spectrum_fft = compute_fft_dif(original_signal)
    fft_time = time.time() - start_time
    
    # Обратные преобразования
    start_time = time.time()
    reconstructed_signal_dft = compute_idft(spectrum_dft)
    idft_time = time.time() - start_time
    
    start_time = time.time()
    reconstructed_signal_fft = compute_ifft(spectrum_fft)
    ifft_time = time.time() - start_time
    
    real_reconstructed_dft = [x.real for x in reconstructed_signal_dft]
    real_reconstructed_fft = [x.real for x in reconstructed_signal_fft]
    
    # Модификация спектра: обнуление частот ниже CUTOFF_FREQUENCY и ослабление остальных
    modified_spectrum = []
    sample_rate = TOTAL_POINTS / DURATION
    freq_step = sample_rate / TOTAL_POINTS
    for i in range(len(spectrum_fft)):
        freq = i * freq_step
        if freq < CUTOFF_FREQUENCY:
            modified_spectrum.append(0j)
        else:
            modified_spectrum.append(spectrum_fft[i] * ATTENUATION_FACTOR)
    
    # Расчёт частотной шкалы и амплитудных спектров
    frequencies = calculate_frequencies(TOTAL_POINTS, DURATION)
    amplitude_spectrum_dft = calculate_amplitude_spectrum(spectrum_dft)[:len(frequencies)]
    amplitude_spectrum_fft = calculate_amplitude_spectrum(spectrum_fft)[:len(frequencies)]
    amplitude_spectrum_modified = calculate_amplitude_spectrum(modified_spectrum)[:len(frequencies)]
    
    print(f"⏱️ Время выполнения DFT: {dft_time:.6f} сек")
    print(f"⏱️ Время выполнения FFT: {fft_time:.6f} сек")
    print(f"🚀 FFT быстрее DFT на {dft_time - fft_time:.6f} сек")
    print(f"⏱️ Время выполнения IDFT: {idft_time:.6f} сек")
    print(f"⏱️ Время выполнения IFFT: {ifft_time:.6f} сек")
    print(f"🚀 IFFT быстрее IDFT на {idft_time - ifft_time:.6f} сек")
    
    # Визуализация результатов
    plot_signals(time_points, original_signal, frequencies,
                 amplitude_spectrum_dft, amplitude_spectrum_fft,
                 amplitude_spectrum_modified, real_reconstructed_dft, real_reconstructed_fft)
    
    # Сохранение восстановленных сигналов в WAV-файлы
    sample_rate_int = round(TOTAL_POINTS / DURATION)
    save_wave_file("reconstructed_signal_dft.wav", real_reconstructed_dft, sample_rate_int)
    print("🔊 Файл 'reconstructed_signal_dft.wav' сохранен")
    
    save_wave_file("reconstructed_signal_fft.wav", real_reconstructed_fft, sample_rate_int)
    print("🔊 Файл 'reconstructed_signal_fft.wav' сохранен")

if __name__ == "__main__":
    main()
