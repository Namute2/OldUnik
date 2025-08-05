# signal_generation.py

from math_utils import custom_sin, custom_cos, custom_power

def generate_wave_component_1(amplitude, power, frequency, time, phase_shift):
    """
    Генерация первой компоненты: a1 * sin^(b1)(v1*t + φ₀)
    """
    return amplitude * custom_power(custom_sin(frequency * time + phase_shift), power)

def generate_wave_component_2(amplitude, power, frequency, time, phase_shift):
    """
    Генерация второй компоненты: a2 * cos^(b2)(v2*t + φ₀)
    """
    return amplitude * custom_power(custom_cos(frequency * time + phase_shift), power)

def combined_signal(time, a1, b1, v1, a2, b2, v2, phase_shift):
    """
    Формирование суммарного сигнала f(t) = U1(t) + U2(t)
    """
    return (generate_wave_component_1(a1, b1, v1, time, phase_shift) +
            generate_wave_component_2(a2, b2, v2, time, phase_shift))

def product_of_components(time, a1, b1, v1, a2, b2, v2, phase_shift):
    """
    Произведение компонент для проверки ортогональности
    """
    return (generate_wave_component_1(a1, b1, v1, time, phase_shift) *
            generate_wave_component_2(a2, b2, v2, time, phase_shift))
