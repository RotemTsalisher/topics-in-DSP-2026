"""
DSP Workbook 2 - Code Exercises (different from Workbook 1)
Run with: python workbook_code_exercises.py
Requirements: numpy, matplotlib; scipy for Welch (Topic 1.4)
Date: 2025-02-08
"""

import numpy as np
import matplotlib.pyplot as plt

# =============================================================================
# Topic 1: Comb filter — multiple τ, then L/R noise simulation
# =============================================================================

def comb_compare_tau(fs=48000, tau_us_list=(25, 50, 100)):
    """
    Question 1.3: Plot |H(f)| in dB for several τ on one axes.
    """
    f = np.linspace(1, fs/2, 2000)
    fig, ax = plt.subplots(1, 1, figsize=(8, 4))
    for tau_us in tau_us_list:
        tau = tau_us * 1e-6
        H_mag = 2 * np.abs(np.cos(np.pi * f * tau))
        H_dB = 20 * np.log10(H_mag + 1e-12)
        ax.plot(f/1000, H_dB, lw=1.5, label=rf'$\tau = {tau_us}\,\mu$s')
    ax.set_xlabel('Frequency [kHz]')
    ax.set_ylabel('Magnitude [dB]')
    ax.set_title('Comb filter: comparison of notch spacing for different delays')
    ax.legend()
    ax.grid(True)
    ax.set_xlim(0, fs/2/1000)
    plt.tight_layout()
    plt.savefig('comb_compare_tau.png', dpi=150)
    plt.show()


def comb_simulate_lr_noise(tau_us=80, fs=48000, duration_s=2.0, nfft=2048):
    """
    Question 1.4: Simulate L/R with delay, form mono, compare Welch PSD to theory.
    """
    try:
        from scipy import signal as scipy_signal
    except ImportError:
        print('Topic 1.4 needs scipy for Welch PSD. Install with: pip install scipy')
        return
    tau = tau_us * 1e-6
    D = int(round(tau * fs))  # integer delay in samples
    N = int(duration_s * fs)
    np.random.seed(42)
    L = np.random.randn(N)
    R = np.zeros(N)
    R[D:] = L[:-D]
    mono = 0.5 * (L + R)
    f, P_L = scipy_signal.welch(L, fs=fs, nperseg=nfft)
    f, P_mono = scipy_signal.welch(mono, fs=fs, nperseg=nfft)
    H_emp_dB = 10 * np.log10(P_mono / P_L + 1e-20)
    H_theory = 2 * np.abs(np.cos(np.pi * f * tau))
    H_theory_dB = 20 * np.log10(H_theory + 1e-12)
    fig, ax = plt.subplots(1, 1, figsize=(8, 4))
    ax.plot(f/1000, H_emp_dB, 'b-', lw=1.5, alpha=0.8, label='Empirical (Welch mono/L)')
    ax.plot(f/1000, H_theory_dB, 'r--', lw=1.2, label='Theory $2|\\cos(\\pi f\\tau)|$')
    ax.set_xlabel('Frequency [kHz]')
    ax.set_ylabel('Magnitude [dB]')
    ax.set_title(f'Comb from L/R noise simulation ($\\tau = {tau_us}\\,\\mu$s, $D = {D}$ samples)')
    ax.legend()
    ax.grid(True)
    ax.set_xlim(0, fs/2/1000)
    plt.tight_layout()
    plt.savefig('comb_simulate_lr.png', dpi=150)
    plt.show()


# =============================================================================
# Topic 2: Polar pattern — front-to-back ratio vs α
# =============================================================================

def polar_front_to_back_ratio():
    """
    Question 2.4: Plot 20*log10(r(0)/r(π)) vs α; r(0)=1, r(π)=2α-1.
    At α=0.5, r(π)=0 (infinite ratio); so we plot for α != 0.5 or cap the value.
    """
    alpha = np.linspace(0, 1, 200)
    r0 = 1.0
    r_pi = 2 * alpha - 1
    # Avoid log(0): use small epsilon or skip near 0.5
    ratio = r0 / np.maximum(np.abs(r_pi), 0.01)
    ratio_dB = 20 * np.log10(ratio)
    ratio_dB = np.minimum(ratio_dB, 40)  # cap for display so plot is readable
    fig, ax = plt.subplots(1, 1, figsize=(6, 4))
    ax.plot(alpha, ratio_dB, 'b-', lw=2)
    ax.axvline(0.5, color='gray', ls='--', label=r'$\alpha=0.5$ (cardioid, null at rear)')
    ax.set_xlabel(r'$\alpha$')
    ax.set_ylabel('Front-to-back ratio [dB] (capped at 40 dB)')
    ax.set_title(r'Front-to-back ratio $r(0)/r(\pi)$ for $r(\theta)=\alpha+(1-\alpha)\cos\theta$')
    ax.legend()
    ax.grid(True)
    plt.tight_layout()
    plt.savefig('polar_front_to_back.png', dpi=150)
    plt.show()
    print('For cardioid (α=0.5): r(π)=0, so ratio is infinite (null at 180°).')


# =============================================================================
# Topic 3: ADSR — exponential attack option, pluck vs pad comparison
# =============================================================================

def adsr_linear_vs_exponential_attack(fs=48000, attack_s=0.05):
    """
    Question 3.3: Compare linear attack vs exponential attack (1 - exp(-t/τ)).
    Use τ such that at t=attack_s the exponential is ~0.95 (τ = attack_s/3).
    """
    n_attack = int(attack_s * fs)
    t = np.arange(n_attack) / fs
    env_linear = np.linspace(0, 1, n_attack)
    tau_a = attack_s / 3.0
    env_exp = 1 - np.exp(-t / tau_a)
    fig, ax = plt.subplots(1, 1, figsize=(7, 4))
    ax.plot(t * 1000, env_linear, 'b-', lw=2, label='Linear attack')
    ax.plot(t * 1000, env_exp, 'r--', lw=2, label='Exponential attack')
    ax.set_xlabel('Time [ms]')
    ax.set_ylabel('Envelope')
    ax.set_title('Attack segment: linear vs exponential')
    ax.legend()
    ax.grid(True)
    plt.tight_layout()
    plt.savefig('adsr_linear_vs_exp_attack.png', dpi=150)
    plt.show()


def adsr_pluck_vs_pad(fs=48000, freq=440, duration_s=1.5):
    """
    Question 3.4: Two tones — pluck ADSR vs pad ADSR; plot envelopes and waveforms.
    """
    def simple_adsr(n_total, n_attack, n_decay, sustain_level, n_release, note_off):
        env = np.zeros(n_total)
        n_sustain_end = min(n_attack + n_decay, note_off)
        env[:n_attack] = np.linspace(0, 1, n_attack)
        if n_decay > 0 and sustain_level < 1:
            decay_seg = sustain_level + (1 - sustain_level) * np.exp(-np.arange(n_decay) / (n_decay/3))
            env[n_attack:n_sustain_end] = decay_seg[:n_sustain_end - n_attack]
        else:
            env[n_attack:n_sustain_end] = sustain_level
        env[n_sustain_end:note_off] = sustain_level
        n_rel = min(n_release, n_total - note_off)
        if n_rel > 0:
            env[note_off:note_off+n_rel] = sustain_level * np.exp(-np.arange(n_rel) / (n_rel/3))
        return env

    n_total = int(duration_s * fs)
    note_off = int(0.7 * duration_s * fs)
    # Pluck: short A, D, low S, short R
    n_a_p, n_d_p = int(0.001 * fs), int(0.05 * fs)
    n_r_p = int(0.05 * fs)
    env_pluck = simple_adsr(n_total, n_a_p, n_d_p, 0.2, n_r_p, note_off)
    # Pad: longer A, D, high S, long R
    n_a_pad, n_d_pad = int(0.15 * fs), int(0.2 * fs)
    n_r_pad = int(0.4 * fs)
    env_pad = simple_adsr(n_total, n_a_pad, n_d_pad, 0.85, n_r_pad, note_off)

    t = np.arange(n_total) / fs
    tone = np.sin(2 * np.pi * freq * t)
    pluck_tone = env_pluck * tone
    pad_tone = env_pad * tone

    fig, axes = plt.subplots(4, 1, sharex=True, figsize=(8, 8))
    axes[0].plot(t, env_pluck, 'b-', label='Pluck envelope')
    axes[0].set_ylabel('Envelope')
    axes[0].legend()
    axes[0].grid(True)
    axes[1].plot(t, pluck_tone, 'b-', alpha=0.9)
    axes[1].set_ylabel('Pluck tone')
    axes[1].grid(True)
    axes[2].plot(t, env_pad, 'green', label='Pad envelope')
    axes[2].set_ylabel('Envelope')
    axes[2].legend()
    axes[2].grid(True)
    axes[3].plot(t, pad_tone, 'green', alpha=0.9)
    axes[3].set_ylabel('Pad tone')
    axes[3].set_xlabel('Time [s]')
    axes[3].grid(True)
    plt.suptitle('Pluck vs Pad ADSR (440 Hz)')
    plt.tight_layout()
    plt.savefig('adsr_pluck_vs_pad.png', dpi=150)
    plt.show()


# =============================================================================
# Topic 4: AGC — hold time, then burst signal
# =============================================================================

def agc_with_hold(x, fs, target_rms=0.2, attack_time_s=0.01, release_time_s=0.1,
                  hold_samples=0, g_min=0.1, g_max=4.0, window_ms=15):
    """
    Question 4.3: AGC with optional hold time (samples) after gain increase.
    """
    n = len(x)
    window = max(1, int(fs * window_ms / 1000))
    eps = 1e-8
    level = np.zeros(n)
    for i in range(n):
        start = max(0, i - window)
        level[i] = np.sqrt(np.mean(x[start:i+1]**2) + eps)
    beta_a = np.exp(-1 / (attack_time_s * fs))
    beta_r = np.exp(-1 / (release_time_s * fs))
    G = np.ones(n)
    g_sm = np.clip(target_rms / (level[0] + eps), g_min, g_max)
    G[0] = g_sm
    hold_remaining = 0
    for i in range(1, n):
        g_desired = np.clip(target_rms / (level[i] + eps), g_min, g_max)
        if g_desired > g_sm:
            g_sm = beta_a * g_sm + (1 - beta_a) * g_desired
            hold_remaining = hold_samples
        else:
            if hold_remaining > 0:
                hold_remaining -= 1
            else:
                g_sm = beta_r * g_sm + (1 - beta_r) * g_desired
        G[i] = g_sm
    return x * G, G


def agc_burst_demo(fs=48000, burst_duration_s=0.5, silence_duration_s=0.5, freq=400):
    """
    Question 4.4: Burst = silence | tone | silence; run AGC and plot input, gain, output.
    """
    n_sil = int(silence_duration_s * fs)
    n_burst = int(burst_duration_s * fs)
    silence = np.zeros(n_sil)
    t_burst = np.arange(n_burst) / fs
    burst = 0.3 * np.sin(2 * np.pi * freq * t_burst)
    x = np.concatenate([silence, burst, silence])
    y, G = agc_with_hold(x, fs, target_rms=0.15, attack_time_s=0.02, release_time_s=0.12,
                         hold_samples=int(0.05 * fs))
    t = np.arange(len(x)) / fs
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(8, 6))
    axes[0].plot(t, x, 'b-', alpha=0.8)
    axes[0].set_ylabel('Input')
    axes[0].grid(True)
    axes[1].plot(t, G, 'green')
    axes[1].set_ylabel('Gain G[n]')
    axes[1].grid(True)
    axes[2].plot(t, y, 'b-', alpha=0.8)
    axes[2].set_ylabel('Output')
    axes[2].set_xlabel('Time [s]')
    axes[2].grid(True)
    plt.suptitle('AGC on burst: silence — tone — silence')
    plt.tight_layout()
    plt.savefig('agc_burst_demo.png', dpi=150)
    plt.show()


# =============================================================================
# Run all (comment out if you don't have scipy for 1.4)
# =============================================================================

if __name__ == '__main__':
    print('Workbook 2 — Code exercises\n')
    print('Topic 1.3: Comb |H(f)| for τ = 25, 50, 100 µs')
    comb_compare_tau()
    print('Topic 1.4: L/R noise simulation vs theory')
    comb_simulate_lr_noise(tau_us=80, duration_s=2.0)
    print('Topic 2.4: Front-to-back ratio vs α')
    polar_front_to_back_ratio()
    print('Topic 3.3: Linear vs exponential attack')
    adsr_linear_vs_exponential_attack()
    print('Topic 3.4: Pluck vs Pad ADSR')
    adsr_pluck_vs_pad()
    print('Topic 4.3 & 4.4: AGC with hold, burst demo')
    agc_burst_demo()
    print('Done. Figures saved in current folder.')
