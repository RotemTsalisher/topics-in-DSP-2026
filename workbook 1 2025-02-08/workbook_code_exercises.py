"""
DSP Workbook - Code Exercises
Run with: python workbook_code_exercises.py
Requirements: numpy, matplotlib (optional: sounddevice or scipy for playback)
Date: 2025-02-08
"""

import numpy as np
import matplotlib.pyplot as plt

# =============================================================================
# Topic 1: Comb filter when mixing L/R to mono
# =============================================================================

def comb_filter_theory_plot(tau_us=50, fs=48000):
    """
    Question 1.3 & 1.4: Plot |H(f)| in dB and first three notch frequencies.
    tau_us: delay in microseconds; fs: sample rate.
    """
    tau = tau_us * 1e-6  # seconds
    f = np.linspace(1, fs/2, 2000)  # avoid DC
    # H(f) = 1 + exp(-j*2*pi*f*tau)  =>  |H(f)| = 2*|cos(pi*f*tau)|
    H_mag = 2 * np.abs(np.cos(np.pi * f * tau))
    H_dB = 20 * np.log10(H_mag + 1e-12)

    # First three notch frequencies: (2k+1)/(2*tau), k=0,1,2
    f_notch = np.array([(2*k + 1) / (2 * tau) for k in range(3)])
    delta_f = 1 / tau

    fig, ax = plt.subplots(1, 1, figsize=(8, 4))
    ax.plot(f/1000, H_dB, 'b-', lw=1.5, label=r'$|H(f)|$ (theory)')
    for fn in f_notch:
        ax.axvline(fn/1000, color='k', ls=':', alpha=0.8)
    ax.set_xlabel('Frequency [kHz]')
    ax.set_ylabel('Magnitude [dB]')
    ax.set_title(f'Comb filter: τ = {tau_us} µs, Δf = {delta_f/1000:.2f} kHz, 1st notch = {f_notch[0]/1000:.2f} kHz')
    ax.legend()
    ax.grid(True)
    ax.set_xlim(0, fs/2/1000)
    plt.tight_layout()
    plt.savefig('comb_filter_Hf.png', dpi=150)
    plt.show()
    return f_notch, delta_f


def mono_mix_with_delay(left, right_delayed):
    """Simple L+R mono sum (e.g. 0.5*(L+R) for unity gain)."""
    return 0.5 * (left + right_delayed)


# =============================================================================
# Topic 2: Omni vs Boom - Polar patterns
# =============================================================================

def polar_pattern(alpha, theta=None):
    """
    Question 2.4: r(theta) = alpha + (1-alpha)*cos(theta).
    alpha=1 => omni, alpha=0.5 => cardioid, alpha=0 => figure-8.
    """
    if theta is None:
        theta = np.linspace(0, 2*np.pi, 200)
    r = alpha + (1 - alpha) * np.cos(theta)
    r = np.maximum(r, 0)  # clip negative for display
    return theta, r


def plot_polar_patterns():
    """Plot omni, cardioid, and figure-8."""
    fig, axes = plt.subplots(1, 3, subplot_kw=dict(projection='polar'), figsize=(10, 4))
    configs = [(1.0, 'Omnidirectional (α=1)'), (0.5, 'Cardioid (α=0.5)'), (0.0, 'Figure-8 (α=0)')]
    for ax, (alpha, title) in zip(axes, configs):
        theta, r = polar_pattern(alpha)
        ax.plot(theta, r, 'b-', lw=2)
        ax.set_title(title)
    plt.tight_layout()
    plt.savefig('polar_patterns.png', dpi=150)
    plt.show()


# =============================================================================
# Topic 3: ADSR envelope
# =============================================================================

def adsr_envelope(fs, duration_s, attack_s, decay_s, sustain_level, release_s, note_off_s=None):
    """
    Question 3.3: ADSR envelope generator.
    Returns envelope array of length duration_s * fs.
    note_off_s: time at which note is released (default: end of duration).
    """
    n_total = int(duration_s * fs)
    if note_off_s is None:
        note_off_s = duration_s
    note_off_sample = int(note_off_s * fs)

    t = np.arange(n_total) / fs
    env = np.zeros(n_total)

    n_attack = int(attack_s * fs)
    n_decay = int(decay_s * fs)

    # Attack: linear 0 -> 1
    if n_attack > 0:
        env[:n_attack] = np.linspace(0, 1, n_attack)

    # Decay: exponential from 1 to sustain_level
    start_decay = n_attack
    end_decay = min(n_attack + n_decay, note_off_sample)
    if end_decay > start_decay and sustain_level < 1:
        n_decay_seg = end_decay - start_decay
        # time constant so that after n_decay_seg we're "mostly" at sustain
        tau = n_decay_seg / 3.0  # ~95% in 3*tau
        env[start_decay:end_decay] = sustain_level + (1 - sustain_level) * np.exp(-np.arange(n_decay_seg) / tau)
    elif end_decay > start_decay:
        env[start_decay:end_decay] = sustain_level

    # Sustain: constant until note-off
    env[end_decay:note_off_sample] = sustain_level

    # Release: exponential from sustain to 0
    n_release = int(release_s * fs)
    release_start = note_off_sample
    release_end = min(note_off_sample + n_release, n_total)
    if release_end > release_start:
        n_rel_seg = release_end - release_start
        tau = n_rel_seg / 3.0
        env[release_start:release_end] = sustain_level * np.exp(-np.arange(n_rel_seg) / tau)
    env[release_end:] = 0
    return env, t


def apply_adsr_to_tone(freq=440, fs=48000, duration_s=1.0, attack_s=0.01, decay_s=0.05,
                       sustain_level=0.3, release_s=0.2, note_off_s=0.6):
    """Question 3.4: Apply ADSR to a sine tone."""
    env, t = adsr_envelope(fs, duration_s, attack_s, decay_s, sustain_level, release_s, note_off_s)
    tone = np.sin(2 * np.pi * freq * t)
    return t, env * tone, env


# =============================================================================
# Topic 4: AGC (Automatic Gain Control)
# =============================================================================

def agc_simple(x, fs, target_rms=0.3, attack_time_s=0.01, release_time_s=0.1,
               g_min=0.1, g_max=4.0, window_ms=20):
    """
    Question 4.3: One-pole AGC with attack/release.
    Level = RMS in short window; gain = target / (level + eps), smoothed.
    """
    n = len(x)
    window = int(fs * window_ms / 1000)
    window = max(window, 1)
    eps = 1e-8

    # RMS in sliding window (simplified: use rect window)
    level = np.zeros(n)
    for i in range(n):
        start = max(0, i - window)
        level[i] = np.sqrt(np.mean(x[start:i+1]**2) + eps)

    # Smooth gain with attack/release
    beta_attack = np.exp(-1 / (attack_time_s * fs))
    beta_release = np.exp(-1 / (release_time_s * fs))

    G = np.ones(n)
    g_sm = target_rms / (level[0] + eps)
    g_sm = np.clip(g_sm, g_min, g_max)
    G[0] = g_sm

    for i in range(1, n):
        g_desired = target_rms / (level[i] + eps)
        g_desired = np.clip(g_desired, g_min, g_max)
        if g_desired > g_sm:
            beta = beta_attack
        else:
            beta = beta_release
        g_sm = beta * g_sm + (1 - beta) * g_desired
        G[i] = g_sm

    y = x * G
    return y, G, level


def agc_demo_signal(fs=48000, duration_s=2.0):
    """Question 4.4: Step level signal for AGC demo."""
    n = int(fs * duration_s)
    t = np.arange(n) / fs
    # Low then high then low
    n_third = n // 3
    x = 0.1 * np.random.randn(n)
    x[:n_third] *= 1.0
    x[n_third:2*n_third] *= 5.0   # step up
    x[2*n_third:] *= 1.0          # step down
    return t, x


# =============================================================================
# Run all exercises (optional: comment out what you don't need)
# =============================================================================

if __name__ == '__main__':
    print('Topic 1: Comb filter theory plot (τ=50 µs)')
    f_notch, delta_f = comb_filter_theory_plot(tau_us=50, fs=48000)
    print(f'  First notch: {f_notch[0]/1000:.2f} kHz, spacing Δf = {delta_f/1000:.2f} kHz')

    print('\nTopic 2: Polar patterns (Omni, Cardioid, Figure-8)')
    plot_polar_patterns()

    print('\nTopic 3: ADSR envelope and applied tone')
    t, tone_adsr, env = apply_adsr_to_tone(freq=440, duration_s=1.2, note_off_s=0.7)
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(8, 4))
    ax1.plot(t, env, 'b-', label='ADSR envelope')
    ax1.legend()
    ax1.set_ylabel('Envelope')
    ax2.plot(t, tone_adsr, 'b-', label='440 Hz with ADSR')
    ax2.set_ylabel('Sample')
    ax2.set_xlabel('Time [s]')
    ax2.legend()
    plt.tight_layout()
    plt.savefig('adsr_tone.png', dpi=150)
    plt.show()

    print('\nTopic 4: AGC on step-level signal')
    t, x = agc_demo_signal(duration_s=2.0)
    y, G, level = agc_simple(x, 48000, target_rms=0.15, attack_time_s=0.02, release_time_s=0.15)
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(8, 6))
    axes[0].plot(t, x, 'b-', alpha=0.8)
    axes[0].set_ylabel('Input')
    axes[1].plot(t, G, 'g-')
    axes[1].set_ylabel('Gain G[n]')
    axes[2].plot(t, y, 'b-', alpha=0.8)
    axes[2].set_ylabel('Output')
    axes[2].set_xlabel('Time [s]')
    for ax in axes:
        ax.grid(True)
    plt.suptitle('AGC: input level step → gain and output')
    plt.tight_layout()
    plt.savefig('agc_demo.png', dpi=150)
    plt.show()

    print('Done. Figures saved as comb_filter_Hf.png, polar_patterns.png, adsr_tone.png, agc_demo.png')
