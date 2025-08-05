# io_utils.py

import wave
import struct

def save_wave_file(filename, signal, sample_rate=44100):
    """
    Сохранение сигнала в WAV-файл
    """
    with wave.open(filename, 'w') as wav_file:
        n_channels = 1
        sampwidth = 2  # 16 бит
        n_frames = len(signal)
        comp_type = "NONE"
        comp_name = "not compressed"
        wav_file.setparams((n_channels, sampwidth, sample_rate, n_frames, comp_type, comp_name))
        
        # Нормализация сигнала
        max_amplitude = max(abs(s) for s in signal) if signal else 1
        if max_amplitude > 0:
            normalized_signal = [s / max_amplitude * 32767 for s in signal]
        else:
            normalized_signal = signal
        
        for s in normalized_signal:
            wav_file.writeframes(struct.pack('<h', int(s)))
