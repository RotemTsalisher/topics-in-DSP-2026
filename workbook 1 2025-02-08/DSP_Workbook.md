# DSP Topics Workbook

A practice workbook for: Comb filters (L/R→mono), Omni vs Boom microphones, ADSR envelopes, and AGC.  
Each section has 1–4 questions with explanations, math examples, and code exercises.

**Date:** 2025-02-08

---

## Topic 1: Comb Filter Effects When Mixing Two Channels to Mono

### Question 1.1 (Theory + Math)

**Q:** When Left and Right are summed to mono with a small inter-channel delay τ, the frequency response (relative to one channel) is \( H(f) = 1 + e^{-j2\pi f\tau} \). Show that the magnitude is \( |H(f)| = 2|\cos(\pi f \tau)| \), and derive the notch frequencies where cancellation is complete.

**Explanation:**

- Write \( e^{-j2\pi f\tau} = \cos(2\pi f\tau) - j\sin(2\pi f\tau) \), so  
  \( H(f) = 1 + \cos(2\pi f\tau) - j\sin(2\pi f\tau) \).
- Use \( 1 + \cos(2\theta) = 2\cos^2\theta \) and \( \sin(2\theta) = 2\sin\theta\cos\theta \):
  - Real part: \( 1 + \cos(2\pi f\tau) = 2\cos^2(\pi f\tau) \)
  - Imaginary part: \( -\sin(2\pi f\tau) = -2\sin(\pi f\tau)\cos(\pi f\tau) \)
- So \( H(f) = 2\cos(\pi f\tau)\bigl[\cos(\pi f\tau) - j\sin(\pi f\tau)\bigr] = 2\cos(\pi f\tau)\, e^{-j\pi f\tau} \).
- Hence \( |H(f)| = 2|\cos(\pi f\tau)| \).

**Notches** occur when \( \cos(\pi f\tau) = 0 \), i.e. \( \pi f\tau = \frac{\pi}{2}(2k+1) \), so:
\[
f_{\text{notch}}(k) = \frac{2k+1}{2\tau}, \quad k = 0,1,2,\ldots
\]
The spacing between consecutive notches is \( \Delta f = 1/\tau \). Example: \( \tau = 80\,\mu\text{s} \Rightarrow \Delta f \approx 12.5\,\text{kHz} \), first notch at \( f_0 = 1/(2\tau) \approx 6.25\,\text{kHz} \).

---

### Question 1.2 (Math)

**Q:** If the right channel is scaled by gain \( g \neq 1 \) before summing, we have \( H(f) = 1 + g\,e^{-j2\pi f\tau} \). Find the minimum magnitude \( |H(f)|_{\min} \) and show that notches no longer reach zero when \( g \neq 1 \).

**Explanation:**

- \( |H(f)|^2 = \bigl|1 + g e^{-j2\pi f\tau}\bigr|^2 = \bigl(1 + g\cos(2\pi f\tau)\bigr)^2 + \bigl(g\sin(2\pi f\tau)\bigr)^2 \).
- Expanding: \( 1 + 2g\cos(2\pi f\tau) + g^2 \). So \( |H(f)| = \sqrt{1 + 2g\cos(2\pi f\tau) + g^2} \).
- Minimum when \( \cos(2\pi f\tau) = -1 \): \( |H(f)|_{\min} = \sqrt{1 - 2g + g^2} = |1 - g| \).
- So the minimum is zero only when \( g = 1 \). For \( g \neq 1 \), notches are "filled" and the comb is less deep.

---

### Question 1.3 (Code)

**Q:** Write a short Python script that: (a) generates a mono mix from two channels with a given delay τ (in seconds), (b) plots the theoretical \( |H(f)| \) in dB vs frequency, and (c) marks the first three notch frequencies.

**Solution (see `workbook_code_exercises.py`):** Use a small delay in samples \( D = \tau \cdot f_s \), compute \( H(f) = 1 + e^{-j2\pi f\tau} \), then \( |H(f)|_{\text{dB}} = 20\log_{10}(2|\cos(\pi f\tau)|) \), and plot with vertical lines at \( f_k = (2k+1)/(2\tau) \) for \( k = 0,1,2 \).

---

### Question 1.4 (Code + Interpretation)

**Q:** Using the code from 1.3, set \( \tau = 50\,\mu\text{s} \) and \( f_s = 48\,\text{kHz} \). What is the first notch frequency and the comb spacing? How would you reduce combing in a real L/R→mono path?

**Explanation:**

- \( \tau = 50\,\mu\text{s} \Rightarrow f_0 = 1/(2\tau) = 10\,\text{kHz} \), \( \Delta f = 1/\tau = 20\,\text{kHz} \).
- To reduce combing: align L and R in time (sample-accurate) before summing, or use a delay compensator on the earlier channel; ensure the same processing (SRC, EQ, etc.) on both channels to avoid extra phase/group-delay differences.

---

## Topic 2: "Omni" vs "Boom" Microphones in Recording Names

### Question 2.1 (Theory)

**Q:** In recording naming conventions, what do "Omni" and "Boom" refer to, and how do their typical polar patterns differ?

**Explanation:**

- **Omni** refers to **omnidirectional** microphones: they capture sound from all directions (polar pattern is a circle in 2D). Names like "Omni L", "Omni Room" indicate that mic's role and/or position.
- **Boom** refers to the **placement** (boom pole) and often the **mic type** on it: usually a **directional** mic (cardioid, supercardioid, or shotgun) to focus on dialogue and reject off-axis noise. "Boom" in the name tells you it's the main close dialogue mic.
- So: "Omni" = polar pattern (pickup); "Boom" = form factor/placement (and usually directional). They are different dimensions of classification.

---

### Question 2.2 (Theory + Naming)

**Q:** Why might a session have both "Boom" and "Omni" tracks, and how would you use their names when editing or mixing?

**Explanation:**

- Boom: primary dialogue, directional, close; Omni: room/ambience or backup, less directional.
- Names help you choose which track to use (e.g. use Boom for clarity, Omni for room tone or redundancy). Consistent naming (e.g. "Boom_01", "Omni_L", "Omni_R") keeps sessions organized and makes automation/templates easier.

---

### Question 2.3 (Math / Polar Pattern)

**Q:** A simple cardioid pattern is often approximated by \( r(\theta) = \alpha + (1-\alpha)\cos\theta \) with \( 0 \le \alpha \le 1 \). What value of \( \alpha \) gives (a) pure omni, (b) pure figure‑8, and (c) cardioid? Sketch the meaning of \( \theta = 0^\circ \) vs \( 180^\circ \).

**Explanation:**

- \( \theta = 0^\circ \): front; \( \theta = 180^\circ \): rear.
- (a) Omni: no dependence on \( \theta \) → \( r(\theta) = 1 \) ⇒ \( \alpha = 1 \), \( (1-\alpha)\cos\theta = 0 \).
- (b) Figure‑8: null at \( 90^\circ/270^\circ \), symmetric front/back with opposite sign → \( \alpha = 0 \) gives \( r = \cos\theta \) (figure‑8).
- (c) Cardioid: null at \( 180^\circ \), so \( r(180^\circ) = \alpha - (1-\alpha) = 0 \) ⇒ \( \alpha = 1/2 \), hence \( r(\theta) = \tfrac{1}{2}(1 + \cos\theta) \).

---

### Question 2.4 (Code)

**Q:** Write a function that, given \( \alpha \), plots the polar pattern \( r(\theta) = \alpha + (1-\alpha)\cos\theta \) for \( \theta \in [0, 2\pi] \). Use it to plot omni, cardioid, and figure‑8.

**Solution (see `workbook_code_exercises.py`):** Use `numpy` for angles and `matplotlib` polar plot; call with \( \alpha = 1 \) (omni), \( \alpha = 0.5 \) (cardioid), \( \alpha = 0 \) (figure‑8).

---

## Topic 3: ADSR Envelope — Theory and Implementations

### Question 3.1 (Theory)

**Q:** What do Attack, Decay, Sustain, and Release mean in an ADSR envelope, and what is the difference between "sustain level" and "sustain time"?

**Explanation:**

- **Attack:** time from note-on to peak amplitude.
- **Decay:** time from peak down to the sustain level.
- **Sustain level:** the level held while the key is held (not a time).
- **Release:** time from note-off (or leaving sustain level) down to zero.
- So "sustain" is a **level**; the "sustain time" is simply how long the key is held (during which the envelope stays at the sustain level until release).

---

### Question 3.2 (Math)

**Q:** Model the envelope in segments: Attack (0 to \( A \)) linear rise, Decay (exponential to sustain level \( S \)), Sustain (constant \( S \)), Release (exponential to 0). Write expressions for \( e(t) \) during Attack and during Decay (from peak 1 to level \( S \) with time constant \( \tau_d \)).

**Explanation:**

- **Attack** (linear, 0 → 1 over time \( A \)):
  \[
  e(t) = \frac{t}{A}, \quad 0 \le t \le A.
  \]
- **Decay** (exponential from 1 to \( S \), time constant \( \tau_d \); let \( t' = t - A \)):
  \[
  e(t) = S + (1 - S)\, e^{-t'/\tau_d}, \quad t' \ge 0.
  \]
  So \( \tau_d \) controls how fast it settles toward \( S \); "decay time" is often defined as time to reach a certain fraction of the way from 1 to \( S \) (e.g. ~63% with one time constant).

---

### Question 3.3 (Code)

**Q:** Implement an ADSR envelope generator in Python: given sample rate, attack time, decay time, sustain level (0–1), and release time, output an envelope array for a note of given duration, with optional note-off time for release.

**Solution (see `workbook_code_exercises.py`):** Build segment by segment: linear attack, exponential decay to sustain, flat sustain, then exponential release after note-off. Use \( e^{-n/(\tau f_s)} \) for exponential segments.

---

### Question 3.4 (Code + Application)

**Q:** Apply your ADSR envelope to a sine tone (e.g. 440 Hz) and play or plot the result. How would you change the envelope to make the sound more "pluck" vs "pad"?

**Explanation:**

- **Pluck:** short attack, short decay, low sustain, short release (e.g. A=1 ms, D=50 ms, S=0.2, R=50 ms).
- **Pad:** longer attack, slow decay, high sustain, long release (e.g. A=200 ms, D=300 ms, S=0.8, R=500 ms). Code: multiply the sine by the envelope and listen or plot.

---

## Topic 4: AGC (Automatic Gain Control) — Theory and Implementations

### Question 4.1 (Theory)

**Q:** What is the purpose of AGC in a DSP chain, and what are the main parameters (e.g. target level, attack/release times, and possibly threshold)?

**Explanation:**

- **Purpose:** Keep perceived loudness or level roughly constant (e.g. for varying input levels or speech in noise), improve consistency for downstream processing or listening.
- **Parameters:** target level (or reference level); attack time (how fast gain increases when level is below target); release time (how fast gain decreases when level is above target); sometimes threshold (only apply AGC above/below a certain level) and max gain / max attenuation to avoid pumping and limit gain range.

---

### Question 4.2 (Math)

**Q:** A simple AGC uses a smoothed level estimate \( L[n] = \beta L[n-1] + (1-\beta)|x[n]| \) and gain \( G[n] = \text{Target} / (L[n] + \epsilon) \). Relate \( \beta \) to attack and release time constants (e.g. for \( 0 < \beta < 1 \)) when you want faster response for "level below target" than for "level above target".

**Explanation:**

- For a first-order smoother \( L[n] = \beta L[n-1] + (1-\beta) u[n] \), the step response has time constant \( \tau \) in samples: \( \tau = -1/\ln\beta \approx (1-\beta)^{-1} \) for \( \beta \) close to 1.
- In seconds: \( \tau_{\text{sec}} = \tau / f_s \). So **attack** (gain-up) might use a smaller \( \tau \) (e.g. smaller \( \beta \)) and **release** (gain-down) a larger \( \tau \) (larger \( \beta \)) to avoid fast gain drops (pumping). So you can use two coefficients: \( \beta_a \) for attack and \( \beta_r \) for release, chosen from desired \( \tau_a \) and \( \tau_r \).

---

### Question 4.3 (Code)

**Q:** Implement a simple one-pole AGC: input buffer `x`, target RMS (or peak) level, attack and release coefficients. Output `y = G[n] * x[n]` with gain updated from a smoothed level estimate.

**Solution (see `workbook_code_exercises.py`):** Compute level (e.g. RMS in a short window or smoothed peak); smooth with attack/release (e.g. use \( \beta_a \), \( \beta_r \) depending on whether level is above or below target); form \( G = \text{target} / (\text{level} + \epsilon) \), clamp G to [G_min, G_max]; multiply samples by G and output.

---

### Question 4.4 (Code + Interpretation)

**Q:** Feed a signal that steps from low level to high level and back. Plot input, gain \( G[n] \), and output. Explain how attack and release times affect the shape of \( G[n] \).

**Explanation:**

- When input level jumps up, gain should drop (release); when it drops, gain should rise (attack). Fast attack → G rises quickly when level goes down; slow release → G falls slowly when level goes up, reducing "pumping". Plotting input, G, and output shows the AGC reacting to level changes and the effect of \( \tau_a \) and \( \tau_r \).

---

## Code Exercises File

All code solutions are collected in **`workbook_code_exercises.py`** (in this folder) so you can run them in order. Requirements: `numpy`, `matplotlib`; for playback (optional): `sounddevice` or `scipy.io.wavfile`.

---

*End of workbook.*
