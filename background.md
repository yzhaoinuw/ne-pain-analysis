# Background cheatsheet

The biology and methods behind this project, in plain terms, for explaining the experiment and analysis to others. Results belong in `reports/` and recording details in [`project_overview.md`](project_overview.md); this file covers the background you need to follow them. To add a topic, write a short section in the same style. Mark anything we haven't checked for this cohort.

## The experiment in two minutes

Mice were implanted with an optical fiber in the brain and EEG/EMG electrodes, and recorded for about 3 h of daytime sleep. The fiber measures two things: **norepinephrine (NE)**, through a green sensor that lights up when NE binds, and **blood volume**, through red fluorescent albumin in the blood. Each mouse was recorded once **before surgery** (March 2025), then had either a **spared nerve injury** (SNI, a chronic pain model; 5 mice) or a **sham** operation (6 mice), and was recorded again **after surgery** (13–18 May 2025). Tina calls the two recordings "baseline" and "day 30"; the surgery dates are not in the data.

During NREM sleep, NE does not stay flat. It rises and falls about once a minute, and each fall lets blood vessels widen. That cycle is thought to support memory and to pump fluid through the brain that clears waste. **The question:** does chronic pain change this NE rhythm and its effect on blood vessels? Tina's earlier cohort suggested faster, larger NE swings in SNI mice. This cohort adds the blood-volume channel.

## Pain model: spared nerve injury (SNI)

- **The surgery.** The sciatic nerve in the thigh splits into three branches: tibial, common peroneal and sural. SNI ties off and cuts the first two and leaves the **sural branch intact ("spared")** (Decosterd & Woolf 2000). **Sham** mice have the same surgery, with the nerve exposed but not touched. Comparing against sham accounts for the effects of surgery, anaesthesia, time and repeated recording.
- **Why cutting nerves causes more pain, not less.** The paw skin served by the cut branches goes numb, but the skin served by the spared sural branch becomes **hypersensitive**. Three processes are involved: (1) the injured fibres fire on their own; (2) the nearby healthy sural fibres become more excitable through inflammation and degeneration around them; (3) the spinal cord turns up its gain (**central sensitisation**) and its pain-damping circuits weaken, so normal touch is relayed as pain.
- **How pain is measured.** Thin von Frey filaments are pressed against the paw. After SNI, a touch too light to bother a normal mouse makes it pull the paw away. That is **mechanical allodynia**, pain from something that shouldn't hurt. (**Hyperalgesia** is a stronger response to something that already hurts.) It starts within days and lasts for months, so the recording **after surgery**, weeks later, catches established chronic pain, not leftover surgical pain.
- **Why it's used:** it mimics human neuropathic pain, where patients often have numb patches next to patches where light touch hurts.

## Pain and sleep

- The link runs both ways. Chronic pain disrupts sleep, and short or broken sleep lowers pain thresholds the next day (review: Finan et al. 2013). That's the reason for the planned **run 3 (sleep deprivation)**.
- In mice with nerve injury, total sleep time often changes little. Tina's earlier cohort showed no difference in sleep amounts or EEG spectra, so the interest lies in the **finer structure within sleep**: the NE rhythm, microarousals and spindles.

## Norepinephrine (NE) and the locus coeruleus

- **NE** (also called noradrenaline) in the brain comes almost entirely from the **locus coeruleus (LC)**, a small brainstem nucleus of only a few thousand neurons that sends fibres to nearly the whole brain. It drives arousal, attention and stress responses. It also acts in pain: the LC is part of the brain's descending pain-control system, and chronic pain is known to change LC activity.
- **Levels by state:** NE is high in wake, lower in NREM and lowest in REM. The LC goes nearly silent in REM, and that silence seems to be needed for REM to happen.
- **The NREM oscillation.** In NREM sleep, LC activity and NE rise and fall roughly every 30–60 s (an "infraslow" rhythm, about 0.02 Hz) (Osorio-Forero et al. 2021; Kjaerby et al. 2022):
  - **Peaks** are moments when the brain is easier to wake, and often coincide with **microarousals**.
  - **Falls and troughs** are when **sleep spindles** cluster, and NREM→REM transitions start from a trough.
  - Larger oscillations went with **better memory** after sleep (Kjaerby et al. 2022).
- **Units.** Tina's earlier figure gives "periods/s". 0.046 periods/s ≈ 2.8 peaks per minute; 0.016 ≈ 1 per minute. Our reports give peaks per minute of NREM.

## Sleep states and how they're scored

- **From EEG (brain waves) and EMG (neck muscle tone):**
  - **Wake:** fast, low EEG and active EMG.
  - **NREM:** large slow EEG waves (delta, 0.5–4 Hz) and low EMG.
  - **REM:** regular theta waves (6–9 Hz) and a flat EMG, because muscles are paralysed in REM.
- Mice sleep mostly in the light phase (our recordings) and in many short bouts, not one long night. Scored here in **1-s epochs** (0/1/2 = Wake/NREM/REM).
- **Microarousal (MA):** a wake bout shorter than 15 s in the middle of NREM. MAs are normal, not a sign of disturbed sleep, and they track the NE peaks. We count NREM + MA together for oscillation measures.
- **Sleep spindles:** bursts of 8–15 Hz EEG lasting about 0.5–3 s in NREM, generated by the thalamus and linked to memory. They are measured from the EEG. **This cohort has only one EEG channel** (`EEGFP`, frontal-parietal).

## Fiber photometry

- An implanted optical fiber carries LED light into the brain and collects the fluorescence that comes back. It reports the **average signal from a small volume of tissue near the fiber tip** (no single cells) at sub-second resolution. The rig is TDT (Tucker-Davis Technologies). Raw files are TDT "tanks", and each session records two mice, one per fiber.
- **GRAB-NE** is a genetically encoded sensor, built from an adrenergic receptor fused to a green fluorescent protein, that **gets brighter when NE binds** (Feng et al. 2019). It reports NE outside the cells, near the fiber. This cohort uses the same paradigm as Tina's earlier GRAB-NE2m in mPFC (prefrontal cortex). *Not confirmed for this cohort.*
- **Two excitation colours:**
  - **465 nm** excites the sensor in its NE-sensitive way.
  - **405 nm** is near the sensor's isosbestic point, the wavelength where its fluorescence barely depends on NE. The 405 signal therefore tracks everything except NE (bleaching, movement, blood) and serves as a reference.
- **ΔF/F (%)** is the change in fluorescence relative to baseline. A value of 5 % means 5 % brighter than baseline.
- **Sizes are relative.** How big ΔF/F gets depends on how much sensor the mouse expresses and where the fiber sits, so absolute values differ between mice and can shift between runs. That's why we compare each mouse with itself (run 2 − run 1), and why a fixed threshold such as "peaks above 1.5 %" can mix signal size into a frequency measure.

## Albumin: the blood-volume channel

- **Albumin**, the main blood protein, is tagged with a red dye and put into the blood. It stays inside vessels, so the red fluorescence at the fiber tracks **how much blood is in the tissue** (blood volume, a proxy for vessel diameter). It is recorded on the `560B`/`560D` channels. *The dye and injection route for this cohort are not confirmed.*
- **NE constricts blood vessels**, mostly through α1-adrenergic receptors on vessel muscle and pericytes. **Expectation:** NE up → vessels narrow → albumin down. In NREM, the NE rhythm therefore drives a slow widening and narrowing of the vessels (**vasomotion**). In REM, NE is lowest and blood volume rises a lot.
- **Why the lab cares (glymphatics).** Cerebrospinal fluid flows into the brain along the spaces around arteries, mostly during sleep, and washes out waste (Xie et al. 2013). NE-driven vasomotion in NREM appears to act as the pump for this flow (Hauglund et al. 2025). If pain disrupts the NE rhythm or how vessels follow it, it could impair the brain's clearance during sleep. That's why Tina's main interest is **NE-albumin coupling**.
- **Optical crosstalk.** Blood absorbs light, most strongly in the violet/blue. More blood under the fiber can dim the green NE signal by itself, with no change in NE. Part of any NE-albumin correlation could therefore be optical rather than biological. Our data show this signature: albumin and 405 are anticorrelated in all good recordings. The coupling analysis has to correct for it.

## Design and statistics, in plain terms

- **Group × run.** The pain effect is **how much SNI mice changed from before to after surgery compared with how much sham mice changed**. A difference after surgery alone could already have existed before surgery, which is what we found for peak rate.
- **One value per mouse.** A 3-h recording has thousands of seconds and dozens of NE peaks, but those aren't independent samples. The mouse is the unit (treating them as independent is called pseudoreplication).
- **Small n.** With 5 vs. 6 mice, only large effects can be detected reliably. "No difference" means none big enough to see, not proof of none.
- Test names, prominence, P90–P10 and CV are explained in the appendix of [`reports/nrem_ne_oscillations.md`](reports/nrem_ne_oscillations.md#terms-explained).

## Not yet known for this cohort

The surgery date for each mouse (recording dates put it around mid-April 2025); brain region and sensor version; albumin dye and how it was given; whether pain behaviour (von Frey) was tested. Questions for Tina are tracked in [`treaty_docs/next_steps.md`](treaty_docs/next_steps.md#follow-ups-for-tina-claude-opus-5-5-effort-low).

## Key references

- Decosterd I, Woolf CJ (2000) *Pain*. Spared nerve injury: an animal model of persistent peripheral neuropathic pain.
- Finan PH, Goodin BR, Smith MT (2013) *J Pain*. The association of sleep and pain: an update and a path forward.
- Feng J et al. (2019) *Neuron*. A genetically encoded fluorescent sensor for rapid and specific in vivo detection of norepinephrine (GRAB-NE).
- Osorio-Forero A et al. (2021) *Curr Biol*. Noradrenergic circuit control of non-REM sleep substates.
- Kjaerby C et al. (2022) *Nat Neurosci*. Memory-enhancing properties of sleep depend on the oscillatory amplitude of norepinephrine.
- Xie L et al. (2013) *Science*. Sleep drives metabolite clearance from the adult brain.
- Hauglund NL et al. (2025) *Cell*. Norepinephrine-mediated slow vasomotion drives glymphatic clearance during sleep.
