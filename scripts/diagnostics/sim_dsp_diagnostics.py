"""
Phase 1 diagnostic (items A1-A4): how much of the pipeline's "tremor-band power"
comes from the grip ramp and from step-like (sample-and-hold) force traces,
versus true 8-12 Hz tremor.

SIMULATION ONLY. Raw force data are not in the repository, so this uses
synthetic trials shaped like the published representative trial
(manuscript Supp. Fig. S1/S2: ~0.5 s at zero force, ~0.6 s ramp, then a
staircase hold) and passes them through the repository's own DSP code
(scripts/gripforce_features.py) unchanged.

Usage (repo root): python3 scripts/diagnostics/sim_dsp_diagnostics.py . docs/diagnostics
"""
import sys
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(repo / "scripts"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

from gripforce_features import (  # repository code, unchanged
    _summarize_trial_signal, _prepare_spectral_signal,
    TRACKING_BAND_HZ, TREMOR_BAND_HZ, HIGHPASS_CUTOFF_HZ, HIGHPASS_FILTER_ORDER,
)

FS = 100.0
N = 294                      # 2.94 s epoch (analysis/03_hero_visuals.qmd: trial_epoch_s)
t = np.arange(N) / FS
rng = np.random.default_rng(20261128)


def pink(n, rng):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / FS)
    f[0] = f[1]
    return np.fft.irfft(X / np.sqrt(f), n)


def make_trial(ramp_s=0.6, latency_s=0.5, tremor_amp=0.003, noise_amp=0.004,
               deadband=0.0, include_ramp=True, rng=rng):
    """Force in units of target (1.0 = target)."""
    if include_ramp:
        x = np.clip((t - latency_s) / ramp_s, 0, 1)
        envelope = 0.5 - 0.5 * np.cos(np.pi * x)          # smooth S-shaped ramp
    else:
        envelope = np.ones(N)
    hold = (tremor_amp * np.sin(2 * np.pi * 10.0 * t + rng.uniform(0, 2 * np.pi))
            + noise_amp * pink(N, rng) / np.std(pink(N, rng)))
    f = envelope * (1.0 + hold)
    if deadband > 0:                                       # sample-and-hold: update only on change > deadband
        y = np.empty_like(f)
        y[0] = f[0]
        for i in range(1, N):
            y[i] = f[i] if abs(f[i] - y[i - 1]) > deadband else y[i - 1]
        f = y
    return f


def feats(force, target=1.0):
    e = (force - target) / target
    return _summarize_trial_signal(e, fs=FS, tracking_band=TRACKING_BAND_HZ,
                                   tremor_band=TREMOR_BAND_HZ, welch_nperseg=None)


rows = []
for deadband in (0.0, 0.01):
    for ramp_s in (0.3, 0.45, 0.6, 0.8, 1.0):
        for amp in (0.0, 0.003, 0.01):
            for rep in range(40):
                full = make_trial(ramp_s=ramp_s, tremor_amp=amp, deadband=deadband)
                f_full = feats(full)
                f_ss = feats(full[150:])                     # 1.5-2.94 s steady-state hold
                rows.append(dict(deadband=deadband, ramp_s=ramp_s, tremor_amp=amp, rep=rep,
                                 tremor_full=f_full["pow_8_12hz"], tracking_full=f_full["pow_05_3hz"],
                                 tremor_ss=f_ss["pow_8_12hz"], tracking_ss=f_ss["pow_05_3hz"]))
sim = pd.DataFrame(rows)
summ = (sim.groupby(["deadband", "ramp_s", "tremor_amp"])
        .agg(tremor_full_median=("tremor_full", "median"),
             tremor_ss_median=("tremor_ss", "median"),
             tracking_full_median=("tracking_full", "median"))
        .reset_index())
summ.to_csv(out / "sim_band_power_summary.csv", index=False)

# Share of full-epoch tremor-band power that the ramp alone produces (no tremor, no noise)
ramp_only = {r: feats(make_trial(ramp_s=r, tremor_amp=0, noise_amp=0))["pow_8_12hz"]
             for r in (0.3, 0.45, 0.6, 0.8, 1.0)}
hold_only = np.median([feats(make_trial(include_ramp=False, tremor_amp=0.003))["pow_8_12hz"]
                       for _ in range(200)])

# Welch segmentation implied by the code: nperseg = min(len, 256), default noverlap = nperseg // 2
seg_rows = []
for n in (150, 200, 256, 294, 345, 445, 535):
    nper = min(n, 256)
    nover = nper // 2
    nseg = 1 + (n - nper) // (nper - nover)
    used = nper + (nseg - 1) * (nper - nover)
    seg_rows.append(dict(epoch_samples=n, epoch_s=n / FS, nperseg=nper, noverlap=nover,
                         n_segments=nseg, samples_used=used, samples_discarded=n - used,
                         freq_resolution_hz=FS / nper))
seg = pd.DataFrame(seg_rows)
seg.to_csv(out / "welch_segmentation.csv", index=False)

# High-pass filter (forward-backward) magnitude at the tracking-band bins actually integrated
sos = signal.butter(HIGHPASS_FILTER_ORDER, HIGHPASS_CUTOFF_HZ, btype="highpass", fs=FS, output="sos")
w, h = signal.sosfreqz(sos, worN=4096, fs=FS)
gain_ff = np.abs(h) ** 2                        # sosfiltfilt squares the magnitude
bins = np.arange(0, 129) * FS / 256
track_bins = bins[(bins >= TRACKING_BAND_HZ[0]) & (bins <= TRACKING_BAND_HZ[1])]
trem_bins = bins[(bins >= TREMOR_BAND_HZ[0]) & (bins <= TREMOR_BAND_HZ[1])]
gain_at = {round(b, 3): float(np.interp(b, w, gain_ff)) for b in track_bins[:4]}

with open(out / "sim_key_numbers.txt", "w") as fh:
    fh.write("SIMULATION (synthetic trials through repository DSP code)\n")
    fh.write(f"Tracking-band bins integrated (Hz): {np.round(track_bins, 3).tolist()}\n")
    fh.write(f"Tremor-band bins integrated (Hz): {np.round(trem_bins, 3).tolist()}\n")
    fh.write(f"filtfilt power gain at first tracking bins: {gain_at}\n")
    fh.write("Ramp-only tremor-band power (no tremor, no noise), by ramp duration (s):\n")
    for r, v in ramp_only.items():
        fh.write(f"  ramp {r:.2f} s: {v:.3e}\n")
    fh.write(f"Hold-only (no ramp) tremor-band power with 0.3% 10-Hz tremor: {hold_only:.3e}\n")
    fh.write(f"Ratio ramp(0.6 s)-only / hold-only tremor power: {ramp_only[0.6] / hold_only:.1f}x\n")
    fh.write("\nWelch segmentation:\n" + seg.to_string(index=False) + "\n")
    fh.write("\nMedian band power by condition:\n" + summ.to_string(index=False) + "\n")

# ---------------- Figure ----------------
fig, ax = plt.subplots(2, 2, figsize=(11, 8))
tr = make_trial(ramp_s=0.6, tremor_amp=0.003, deadband=0.01, rng=np.random.default_rng(3))
ax[0, 0].plot(t, tr, color="#0072B2", lw=1.4)
ax[0, 0].axhline(1, ls="--", color="grey", lw=0.8)
ax[0, 0].axvspan(0, 2.56, color="#E69F00", alpha=0.12, label="Samples Welch actually uses (0-2.56 s)")
ax[0, 0].axvspan(1.0, 2.94, color="#009E73", alpha=0.12, label="Candidate steady-state window")
ax[0, 0].set(title="A. Synthetic trial shaped like Supp. Fig. S1\n(0.5 s at zero, 0.6 s ramp, 1% sample-and-hold)",
             xlabel="Time from grip-cue onset (s)", ylabel="Force / target")
ax[0, 0].legend(fontsize=8, loc="lower right")

for sig_, lab, col in ((tr, "Full epoch (as analysed)", "#D55E00"), (tr[100:], "Steady state (1.0-2.94 s)", "#009E73")):
    e = _prepare_spectral_signal(sig_ - 1.0, fs=FS)
    f, p = signal.welch(e, fs=FS, nperseg=min(len(e), 256))
    ax[0, 1].semilogy(f, p, label=lab, color=col)
for band, c in ((TRACKING_BAND_HZ, "#009E73"), (TREMOR_BAND_HZ, "#CC79A7")):
    ax[0, 1].axvspan(*band, color=c, alpha=0.12)
ax[0, 1].set(xlim=(0, 20), title="B. PSD of the same trial, repository pipeline", xlabel="Hz", ylabel="PSD")
ax[0, 1].legend(fontsize=8)

zrows = []
zrng = np.random.default_rng(7)
for k in (1, 4, 8, 12):
    for rep in range(40):
        tr_k = make_trial(ramp_s=0.6, tremor_amp=0.003, rng=zrng)[(np.arange(N) // k) * k]
        ho_k = make_trial(include_ramp=False, tremor_amp=0.003, rng=zrng)[(np.arange(N) // k) * k]
        a, b = feats(tr_k), feats(ho_k)
        zrows.append(dict(upd=FS / k, trem=a["pow_8_12hz"] / b["pow_8_12hz"], trk=a["pow_05_3hz"] / b["pow_05_3hz"]))
z = pd.DataFrame(zrows).groupby("upd").median().reset_index()
z.to_csv(out / "sim_zoh_ratio.csv", index=False)
ax[1, 0].loglog(z.upd, z.trem, "o-", color="#CC79A7", label="8-12 Hz ('tremor')")
ax[1, 0].loglog(z.upd, z.trk, "s-", color="#009E73", label="0.5-3 Hz ('tracking')")
ax[1, 0].axhline(1, color="grey", ls=":")
ax[1, 0].set(title="C. Band power, full epoch / hold-only (same 0.3% tremor)\nby effective force-update rate (zero-order hold)",
             xlabel="Effective update rate of logged force (Hz)", ylabel="Ratio (log)")
ax[1, 0].legend(fontsize=8)

ax[1, 1].semilogx(w[1:], gain_ff[1:], color="black")
for b in track_bins:
    ax[1, 1].axvline(b, color="#009E73", alpha=0.4, lw=0.8)
ax[1, 1].axvline(0.5, color="grey", ls=":")
ax[1, 1].set(xlim=(0.1, 20), title="D. Power gain of 0.5-Hz 4th-order Butterworth, sosfiltfilt\n(green = tracking-band bins integrated)",
             xlabel="Hz", ylabel="|H(f)|^2")
fig.suptitle("SIMULATION — mechanism check using the repository's DSP code; not participant data", fontsize=11, color="#B00020")
fig.tight_layout()
fig.savefig(out / "diag_A1-A4_simulation.png", dpi=150)
print((out / "sim_key_numbers.txt").read_text())
