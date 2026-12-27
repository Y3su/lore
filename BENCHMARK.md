# Fable CPU audition

Ryzen 7 5700G, 8 cores and 16 hardware threads, Windows, approximately 14 GB usable system RAM. One cold process per Kokoro model. The times include loading Python libraries and models, rendering ten lines, inserting nine short pauses, and writing the WAVs. Peak values are the Python process peak working set. Other programs were running and model downloads were active. Results are single runs, not guaranteed throughput.

| Kokoro ONNX | First clip ready | Total time | Audio duration | Peak working set | RMS | Clipped samples |
|---|---:|---:|---:|---:|---:|---:|
| INT8 Preview | 3.39 s | 12.51 s | 27.76 s | 292 MiB | −22.23 dBFS | 0 |
| Full precision Production | 5.12 s | 14.25 s | 27.74 s | 509 MiB | −22.09 dBFS | 0 |

The narrator, Elias and Luna are distinct. Words in both versions are easy to follow, but the accusation sounds restrained. Full precision did not make an obvious difference to emotional range. The small difference in total length hides individual differences of up to about 64 milliseconds. Use final audio timings for animation.

The separate fixed-shot export at exports/20261227-230201-197a7 lasts 30.011 seconds and includes overlaps. The ten original recordings are the preview renders. validate.py confirmed 187 mouth cues, captions for all lines and matching track sums. These checks verify timing and file structure. A human animator should still review the mouth poses.

The editor was checked in the desktop in-app browser. The orange waveform mark, serif headings, two-column script and line inspector, selected row, circular speaker initials and docked playback follow the visual concept. The live editor uses the generated script, a Paste script action, timing and cast controls, and actual take counts. The available browser surface was narrower than the concept. Render line added a separate production take that persisted through reload. Seeking to 13 seconds and starting playback advanced the clock.


## Directed speech

VoxCPM2 ran locally in llama-tts on six CPU threads. Each take starts a separate process. These are wall times with loading included. Peak working sets are sampled Windows process values.

| Take | Output | Wall time | Peak working set |
|---|---:|---:|---:|
| Designed reference | 5.44 s | 43.51 s | 3733 MiB |
| Hushed disbelief | 2.56 s | 26.95 s | 4144 MiB |
| Angry accusation | 3.36 s | 34.80 s | 4145 MiB |

Listen to auditions/acting/comparison.wav. Both readings use the same synthetic reference and identical words. The second has more force and a longer lead-in. It falls short of a full shout, and the first sounds soft rather than fully whispered. The voice remained recognizable in this pair. This is a subjective listening check. No independent listener, real actor sample, or long-term consistency trial was available. Laughter, crying and breath cues remain untested.

Fable uses the name Finn for this generated voice. Its local source is auditions/acting/cast.wav, copied to library/fablecast.wav. A smoke test using a Python audit hook that blocked outbound Python connections rendered an additional Kokoro preview successfully. The computer remained connected to the network.

## Mixed scene

The exported showcase uses Finn for four lines, plus full precision Kokoro for Luna and the narrator. It runs 31.51 seconds with 189 mouth cues and three isolated tracks. The new 2.72 second delivery contains a breath and pause. The 3.84 second urgent line sounded frightened but did not deliver the requested laugh. The two repeated questions intentionally contrast the same words in different takes.

## Delivery trials

The first trial featured three examples. The comparison file in auditions/direction plays the early and improved attempts at each delivery in pairs. This is a listening test with different directions and takes, not a controlled service comparison. The laugh includes a scripted vocalization. For Finn, a higher-energy synthetic reference helped the shout more than louder playback.

New end-to-end CPU runs through the local render API took 25.50 s for a 2.08 s shout, 34.87 s for a 3.84 s laugh, and 30.81 s for a 2.72 s whisper using the Luna preset. These are single runs. All three rendered without a paid API. The curated whisper in Finn.wav uses Finn rather than Luna. The highest sample in the three curated clips remained below digital full scale. Exact results vary by text and reference.

## Finn and Luna consistency test

The reels in `auditions/cast` use “Wait! Come back! I need you here!” throughout. Each row compares the processed 24 kHz take against the original voice using local CAMPPlus cosine similarity. The first number is the intended speaker and the second is the other actor.

| Delivery | Finn | Luna |
| --- | --- | --- |
| Natural | .728 / .019 | .502 / .141 |
| Whisper | .634 / .026 | .292 / .037 |
| Laugh | .625 / .029 | .379 / .100 |
| Shout | .523 / .057 | .381 / .094 |

The stronger shouts traded some similarity for urgency compared with the first projected takes (.631 Finn and .457 Luna). The longer Luna reference and lighter direction improved her whisper from .138 to .292 and her laugh from .295 to .379. All three emotional Luna clips still trigger a review. The strongest Luna variant scored .291 and was excluded. Run `cast_report.py` to rebuild the listening reels and measurements from saved trials. The “project” rows are controls and “call” rows are selected shouts.

A second line, “Get down! The bridge is falling!”, rendered through the running app in 12.47 s for Finn and 22.22 s for Luna. Both clips lasted 1.92 s. Own and other scores were .633 / .091 and .502 / .188 respectively. Adding a panicked warning direction made Luna slightly more emphatic and reduced her own score to .420. Her default sounds more like a firm warning than a yell here. The test covers two synthetic voices and two short English lines. Distinguishing two different voices cannot establish that a listener will hear exactly the same person in every take.
