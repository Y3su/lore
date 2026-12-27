![Lore, an open book with a voice waveform beside the lighthouse at dusk](docs/brand/lore-banner.svg)

<p align="center">
  <a href="https://github.com/Y3su/lore/actions/workflows/check.yml"><img src="https://github.com/Y3su/lore/actions/workflows/check.yml/badge.svg" alt="Source checks"></a>
  <img src="https://img.shields.io/badge/Python-3.14-252735?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/Windows-CPU-252735" alt="Windows CPU">
  <img src="https://img.shields.io/badge/voice_generation-offline-ED3D0C" alt="Offline voice generation">
</p>

# Lore

**Direct a voice cast for your animated short, one line at a time.**

Lore turns an English script into narration, character dialogue and timed mouth cues on a Windows PC. Try a whisper, compare two readings of a shout, then lock the take that works. When the scene is ready, export the audio and timing data together for your animation code.

[Start locally](#start-locally) · [Studio preview](#studio-preview) · [Animation handoff](#animation-handoff) · [Performance](#performance) · [Studio guide](docs/GUIDE.md)

## Start locally

**On the configured studio PC**, double-click **Start Lore.cmd**, leave the console open and visit [the local editor](http://127.0.0.1:8764/). If you used Fable, open Lore in the same browser profile to keep your active scene. The original launcher still works.

**On a fresh clone**, follow the [runtime and model checklist](docs/GUIDE.md#components). Git contains the source and documentation. You need the local models, Windows tools and demo audio separately. Voice generation runs offline once installed, with no API key or subscription.

## Studio preview

![The Lighthouse in Lore with the script, delivery controls, takes and scene waveform](docs/brand/lore-editor.png)

### Try a scene in The Lighthouse

1. Play the opening exchange. Select Elias’s line **“Wait. Do you hear that? Someone’s knocking on the glass.”**
2. Choose **Whisper** and add a direction such as *Keep your voice low so the person outside can’t hear you.*
3. Select **Render line**. Listen to the new take beside the original. Use **Check voice** if Lore flags a possible change in the character’s voice.
4. Lock your preferred take. Change the next line without regenerating the rest of the scene.

For a new script, choose **Paste script** and put each speaker on a separate line.

```text
Narrator: The lantern flickered twice.
Elias: Did you see that?
Luna: I did. And I think it saw us.
```

### Choose a delivery

| Goal | Control | What to listen for |
| --- | --- | --- |
| Block out the scene | Preview · Kokoro INT8 | Rhythm, gaps and overlaps |
| Record a natural reading | Production · full precision Kokoro | Clarity and timing changes |
| Direct a character | Whisper, Shout, Scream or Laugh · VoxCPM2 | Emotion, accent and any extra words |
| Keep the same voice across deliveries | Match the acting voice for natural lines | Compare a calm take with the strongest emotion |

Use **Shout** for a projected warning and **Scream** for a short, desperate cry. Luna can automatically retry once if her voice drifts. [How the retry works](docs/GUIDE.md#scream).

Use **Hear examples** to audition Finn and Luna saying the same words four ways. For your own cast, start with a preset, describe an original voice or use a 5–30 second WAV from a consenting speaker. Listen before approving each take. Speaker similarity is a review aid, especially for breathy or forceful lines.

## Animation handoff

**Script first** · Render the performances, then animate against the exported timestamps.

**Animation first** · Import [timed dialogue](timing-example.json) or set shot windows in the editor. Rerecord lines that overrun a shot.

| Export | How to use it |
| --- | --- |
| `mix.wav` | Play the complete scene against a single audio clock. |
| `track-*.wav` | Mix speakers separately. Mute the full mix when using these tracks. |
| `scene.json` | Read absolute line and mouth cue times in seconds, including overlapping speakers. |
| `captions.srt` | Import subtitles into the video editor. |
| `preview.html` | Check lip sync at half speed and save corrected cues before animating. |

Keep the export folder together. For an editable backup, save the project JSON and its local `library` folder too. Git excludes recordings, generated takes and exports.

## Performance

On a Ryzen 7 5700G, a ten-line scene produced about 28 seconds of speech in **12.51 seconds** with Preview and **14.25 seconds** with Production. Directed acting is slower. A separate 1.92-second shout took 12.47 seconds for Finn and 22.22 seconds for Luna.

These were single CPU runs. Luna’s more forceful readings sometimes sounded like firm warnings, and whispers were harder to match to her natural voice. See [listening notes, timing tests and speaker comparisons](BENCHMARK.md).

## Project resources

[Studio guide](docs/GUIDE.md) · [Source checkout](docs/GUIDE.md#source-checkout) · [Vector logo](docs/brand/lore-logo.svg) · [PNG icon](docs/brand/lore-logo.png) · [Wordmark](docs/brand/lore-wordmark.svg) · [Banner](docs/brand/lore-banner.svg)
