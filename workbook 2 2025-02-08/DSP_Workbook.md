# DSP Topics Workbook 2

A second set of exercises for: Comb filters (L/R→mono), Omni vs Boom microphones, ADSR envelopes, and AGC.  
Same topics, different questions—theory, math, code, and explanations.

**Date:** 2025-02-08

---

## Topic 1: Comb Filter Effects When Mixing Two Channels to Mono

### Question 1.1 (Theory + Math)

**Q:** For the L+R mono sum with delay τ, $|H(f)| = 2|\cos(\pi f\tau)|$. Where are the **peak** frequencies (maximum gain) and how are they related to the notch frequencies? Derive $f_{\text{peak}}(k)$ and the spacing between peaks.

**Explanation:**

- Peaks occur when $|\cos(\pi f\tau)| = 1$, i.e. $\pi f\tau = k\pi$ for integer $k$, so $f = k/\tau$. Thus:
$$
f_{\text{peak}}(k) = \frac{k}{\tau}, \quad k = 0, 1, 2, \ldots
$$
- So peak spacing is $\Delta f_{\text{peak}} = 1/\tau$, same as notch spacing. Notches sit exactly midway between consecutive peaks: $f_{\text{notch}}(k) = (2k+1)/(2\tau) = f_{\text{peak}}(k) + 1/(2\tau)$.

---

### Question 1.2 (Math)

**Q:** You measure the first null of the comb at 6.25 kHz. (a) What is the inter-channel delay τ? (b) You want the first null at 4 kHz instead—what τ should you use?

**Explanation:**

- (a) First null: $f_{\text{notch}}(0) = 1/(2\tau)$. So $\tau = 1/(2 f_{\text{notch}}(0)) = 1/(2 \times 6250) = 80\,\mu\text{s}$.
- (b) For first null at 4 kHz: $\tau = 1/(2 \times 4000) = 125\,\mu\text{s}$. Larger τ moves the first notch lower and makes the comb denser.

---

### Question 1.3 (Code)

**Q:** Plot the theoretical $|H(f)|$ in dB for three different delays: $\tau = 25$, $50$, and $100\,\mu\text{s}$ on a single set of axes (e.g. $f_s = 48$ kHz, $0 \le f \le f_s/2$). Compare notch spacing and first-notch frequency for each.

**Solution (see `workbook_code_exercises.py`):** For each τ compute $|H(f)| = 2|\cos(\pi f\tau)|$, convert to dB, and plot over the same frequency vector. You should see: smaller τ → wider notch spacing and higher first notch; larger τ → denser comb and lower first notch.

---

### Question 1.4 (Code + Interpretation)

**Q:** Simulate the comb from real signals: generate white noise as the left channel, create the right channel by delaying the left by $D = \tau f_s$ samples (use a simple integer delay or a fractional-delay filter). Form mono as $(L+R)/2$, then estimate the magnitude response by Welch PSD of mono divided by PSD of left. Overlay the theoretical curve $2|\cos(\pi f\tau)|$ and comment.

**Solution (see `workbook_code_exercises.py`):** Generate `L = randn(N)`, `R = delay(L, D)`, `mono = 0.5*(L+R)`. Use `scipy.signal.welch` or similar; plot $10\log_{10}(P_{\text{mono}}/P_L)$ vs frequency and overlay $20\log_{10}(2|\cos(\pi f\tau)|)$. They should match for integer delay; small differences can come from estimation and windowing.

---

## Topic 2: "Omni" vs "Boom" Microphones in Recording Names

### Question 2.1 (Theory)

**Q:** In what recording situations would you prefer an **omnidirectional** mic over a **directional (boom)** mic, and when would you prefer the boom? Give two concrete scenarios for each.

**Explanation:**

- **Prefer omni:** (1) Capturing natural room sound or ambience where you want even pickup from all directions. (2) When the source moves (e.g. actor walking) and you want to avoid off-axis coloration from a directional mic. (3) When minimal proximity effect and flat response are more important than rejection.
- **Prefer boom (directional):** (1) Dialogue in noisy environments where you need rejection of room noise and reflections. (2) When you want a single, focused close perspective (e.g. main dialogue) and will use other mics for room. (3) When you need to “reach” the source from a fixed stand without moving the mic into frame.

---

### Question 2.2 (Theory + Naming)

**Q:** Propose a clear **track-naming scheme** for a session that has: one boom mic, two room omnis (left and right), and one lavalier. Include channel role and, if useful, position or number.

**Explanation:**

- Example: `Boom`, `Omni_L`, `Omni_R`, `Lav` (or `Lav_Talent1`). Alternative: `Boom_01`, `Room_L`, `Room_R`, `Lav_01`. Consistency (e.g. all caps or all with suffix) and clarity of role (Boom = primary dialogue, Omni = room, Lav = backup/close) make editing and mixing easier and avoid confusion when pushing to Git or sharing sessions.

---

### Question 2.3 (Math / Polar Pattern)

**Q:** For the cardioid pattern $r(\theta) = \tfrac{1}{2}(1 + \cos\theta)$, at what angle $\theta$ (in degrees) is the response **3 dB below** the front response? (Front is $\theta = 0$, so $r(0)=1$; find $\theta$ such that $r(\theta)/r(0) = 1/\sqrt{2}$.)

**Explanation:**

- We need $r(\theta) = 1/\sqrt{2}$, so $\tfrac{1}{2}(1 + \cos\theta) = 1/\sqrt{2}$, hence $\cos\theta = 2/\sqrt{2} - 1 = \sqrt{2} - 1 \approx 0.414$. Thus $\theta \approx \arccos(0.414) \approx 65.5^\circ$ (and by symmetry, about $294.5^\circ$ on the other side). So the “−3 dB” beamwidth is roughly symmetric around the front.

---

### Question 2.4 (Code)

**Q:** For the pattern $r(\theta) = \alpha + (1-\alpha)\cos\theta$, compute and plot **front-to-back ratio** in dB, i.e. $20\log_{10}(r(0)/r(\pi))$, as a function of $\alpha$ for $\alpha \in [0, 1]$. For $\alpha = 0.5$ (cardioid), what is the numerical value?

**Solution (see `workbook_code_exercises.py`):** $r(0) = \alpha + (1-\alpha) = 1$, $r(\pi) = \alpha - (1-\alpha) = 2\alpha - 1$. So ratio $= 1/|2\alpha - 1|$ (for $\alpha \neq 0.5$); in dB, $20\log_{10}(1/|2\alpha-1|)$. For cardioid $\alpha = 0.5$, $r(\pi)=0$ so the ratio is infinite (null at rear). Plot over $\alpha \in [0, 0.49] \cup [0.51, 1]$ or show as “tending to infinity” at 0.5.

---

## Topic 3: ADSR Envelope — Theory and Implementations

### Question 3.1 (Theory)

**Q:** How does **shortening the attack time** affect the perceived onset of a note (e.g. “click”, “brightness”)? How do **decay time** and **sustain level** together affect whether a sound feels more “plucked” or “sustained”?

**Explanation:**

- **Short attack:** Faster rise to peak makes the transient more prominent and can add a percussive “click” or brighter attack; very short attack (e.g. < 1 ms) can sound like a hard onset. **Long attack** softens the start and can make the note feel like it “swells”.
- **Decay + sustain:** Short decay and **low** sustain level → level drops quickly after the peak and stays low → more “plucked” or “percussive”. Long decay and **high** sustain level → level settles to a high plateau → more “sustained” or “pad-like”. So pluck ≈ short decay + low sustain; pad ≈ longer decay + high sustain.

---

### Question 3.2 (Math)

**Q:** For an **exponential release** from 1 to 0, $e(t) = e^{-t/\tau_r}$ (with $t \ge 0$). After how many time constants $T/\tau_r$ does the envelope reach **0.01** (about −40 dB)? Generalize: after how many $\tau_r$ does it reach $e^{-n}$?

**Explanation:**

- Set $e^{-T/\tau_r} = 0.01$, so $T/\tau_r = \ln(100) \approx 4.6$. So after about **4.6 time constants** the release is at −40 dB.
- To reach $e^{-n}$: $e^{-T/\tau_r} = e^{-n}$ ⇒ $T/\tau_r = n$. So “number of time constants” equals $n$ for the level $e^{-n}$ (e.g. $n=5$ ⇒ about −43.4 dB after $5\tau_r$).

---

### Question 3.3 (Code)

**Q:** Implement an ADSR that supports **exponential attack** as an option: attack segment $e(t) = 1 - e^{-t/\tau_a}$ (from 0 to 1) instead of linear. Plot two envelopes on the same axes—one with linear attack and one with exponential attack (same attack “time” in a sensible sense, e.g. time to reach ~63% or 95%)—and compare the shape.

**Solution (see `workbook_code_exercises.py`):** Define attack time so that linear reaches 1 at $t=A$ and exponential reaches $1 - e^{-A/\tau_a}$; e.g. choose $\tau_a = A/3$ so that at $t=A$ exponential is $1 - e^{-3} \approx 0.95$. Plot both envelope segments for $t \in [0, A]$ and compare: exponential is softer at the very start, linear is constant slope.

---

### Question 3.4 (Code + Application)

**Q:** Generate **two** tones (e.g. 440 Hz): one with a “pluck” ADSR (short A, short D, low S, short R) and one with a “pad” ADSR (longer A, longer D, high S, long R). Plot both **envelopes** and the two **waveforms** (envelope × sine) in one figure (e.g. 2×1 or 4×1 subplots). Describe the audible difference in one sentence.

**Solution (see `workbook_code_exercises.py`):** Build `env_pluck` and `env_pad` with different A, D, S, R; form `tone_pluck = env_pluck * sin(2πft)`, `tone_pad = env_pad * sin(2πft)`. Subplot: envelopes then waveforms. Pluck will decay quickly and sound short and percussive; pad will swell and sustain longer.

---

## Topic 4: AGC (Automatic Gain Control) — Theory and Implementations

### Question 4.1 (Theory)

**Q:** What is **“pumping”** (or “breathing”) in AGC, and which **parameters** (attack time, release time, hold time, threshold) can help reduce it? Explain briefly.

**Explanation:**

- **Pumping:** Gain drops when the signal gets loud (e.g. speech vowel) and then rises again when the signal gets quiet (e.g. consonant or pause), causing audible level “pumping” or “breathing”.
- **Ways to reduce it:** (1) **Slower release** so gain does not rise too quickly in short pauses. (2) **Hold time:** after increasing gain, hold the new gain for a short period before allowing release, so brief silences don’t boost gain. (3) **Threshold:** only apply AGC when level is below a target (or use a “knee”) so loud passages don’t trigger as much gain reduction. (4) **Faster attack** can make gain react quickly to rises in level, but too fast can still sound jumpy; balancing attack and release is key.

---

### Question 4.2 (Math)

**Q:** For the one-pole level smoother $L[n] = \beta L[n-1] + (1-\beta) u[n]$ with $u[n]=1$ for $n \ge 0$ and $L[-1]=0$, the step response is $L[n] = 1 - \beta^{n+1}$. How many samples $n$ does it take for $L[n]$ to reach **90%** of the final value 1? Express $n$ in terms of $\beta$.

**Explanation:**

- We need $1 - \beta^{n+1} = 0.9$, so $\beta^{n+1} = 0.1$, hence $n+1 = \ln(0.1)/\ln(\beta) = (-\ln 10)/\ln\beta$, and $n = \frac{-\ln 10}{\ln\beta} - 1$. For $\beta$ close to 1, $\ln\beta \approx \beta - 1$, so $n \approx \frac{2.3}{1-\beta} - 1$. So “time to 90%” in samples is about $2.3/(1-\beta)$ for large $\beta$. This relates release (or attack) coefficient to a concrete settling time.

---

### Question 4.3 (Code)

**Q:** Implement an AGC that includes a **hold time**: after the gain **increases** (because level dropped), keep the gain **fixed** for $H$ samples before allowing it to decrease again. Feed a step-down signal (high level then low level) and plot gain vs time with and without hold. Comment on the effect.

**Solution (see `workbook_code_exercises.py`):** Track “samples since last gain increase”; when gain goes up, set a hold counter to $H$. While hold &gt; 0, do not apply release (do not decrease gain). After hold expires, allow normal release. Plot shows a flat “plateau” of gain for $H$ samples after the step down, then decay—reducing pumping after short dips.

---

### Question 4.4 (Code + Interpretation)

**Q:** Create a **burst** signal: e.g. 0.5 s silence, 0.5 s of a tone or noise at one level, then 0.5 s silence. Run it through your AGC and plot **input**, **gain**, and **output** vs time. Describe how the gain responds to the burst and the silences.

**Solution (see `workbook_code_exercises.py`):** Build `x = [zeros, tone_or_noise, zeros]`, run through AGC, plot three subplots. During first silence gain may be high (maxed); when burst starts, level rises and gain drops; during second silence, level drops and gain rises (attack). Output should be more level than input; gain trace shows the AGC “following” the burst and silences—useful for debugging attack/release and hold.

---

## Code Exercises File

All code for this workbook is in **`workbook_code_exercises.py`** in this folder. Run with `python workbook_code_exercises.py`. Requirements: `numpy`, `matplotlib`; for Welch PSD (Topic 1.4): `scipy`.

---

*End of workbook 2.*
