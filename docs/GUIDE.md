# Lore

A local Windows voiceover editor for personal animated shorts. Start with **Start Lore.cmd** and keep its console open. The editor runs at http://127.0.0.1:8764/ on this PC. The installed runtime uses Python 3.14, ONNX Runtime on CPU, and local model files. No API keys or cloud service are required. Use the same browser profile between sessions.

## First scene

- Press the black play button to hear The Lighthouse. Click the waveform to seek. Select a line, change the voice or pace, and render it. Use the radio buttons to compare and restore recorded takes. Lock any take that must not change.
- Use the pencil next to the title to save a project JSON, start a new scene or import JSON. The active scene is saved in browser storage. Project JSON references files in library, so keep that folder with your backups. Scene exports are portable audio packages, separate from editable project backups.
- Paste script accepts one line per speaker, such as **Luna: I thought you left.** Use Voices to rename a preset. Presets are shared across lines and each preset has one character name per project.
- Preview uses INT8 Kokoro. Production uses full precision Kokoro. These are two numerical formats for the same English voices. Full precision does not guarantee a more dramatic reading. Try punctuation and pace. Render scene works through unlocked lines. Stop after line finishes the current render. When auditioning an alternative to an existing production take, select it in Takes to use it.
- For custom voices use **Voices**. Add an original voice description or a 5–30 second WAV of yourself or someone who authorized cloning. Keep references clean and dry. Custom voices use the separate experimental VoxCPM2 engine. Set the acting direction per line. This engine has one render setting and can be slow on CPU. Listen carefully for extra words or changes to the actor's identity.
- For fixed shots expand **Shot timing & cast**. Enter start and end in seconds. A blank start follows the previous clip and gap. Shorten or rerecord an overrun. Changing pace on a preset generates a new take. Custom voices can use a spoken pace direction. For animation first, import a file like timing-example.json via the pencil menu.
- Export scene writes a new folder inside exports. Give the animation coder that folder's README and scene.json. Use either mix.wav or the individual track files. Clip starts and mouth cues in the JSON are absolute scene seconds. Mouth shapes are estimates. Correct individual start/end/shape entries in the exported JSON if necessary.
- Only share files you intend to provide. The app keeps audio, custom reference recordings, take history and local logs on disk. Use permission and license terms appropriate to each voice. No original actor recordings were supplied for the tests.

## Reproduce the measurements

In this folder use .venv\Scripts\python.exe with bench.py preview or bench.py full. Each run starts fresh and writes WAV files and a metrics JSON in auditions. Run validate.py to check stems, caption counts, timestamps, mouth cues and fixed-window rejection. Run vox.py to test a synthetic character with two acting directions. Exit the studio before benchmarking on low memory systems.

## Components

- [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) and [kokoro-onnx release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). Files under models include 92 MB INT8 and 326 MB full ONNX, plus a 28 MB voice pack. The app lists the American and British presets only.
- [VoxCPM2 GGUF](https://huggingface.co/ggml-org/VoxCPM2-GGUF) uses the Q8_0 backbone and BF16 projector, about 3.57 GB total. The [llama.cpp Windows CPU release](https://github.com/ggml-org/llama.cpp/releases/tag/b13732) is in llama.
- [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync/releases/tag/v1.14.0) for English cues. Keep its Windows release files together under lip.
- Python package pins are in requirements.txt. To rebuild the environment, use python -m venv .venv and .venv\Scripts\python.exe -m pip install -r requirements.txt. Keep models, library, auditions and binaries in place. The demo uses auditions/preview/0.wav through 9.wav.
- If a custom take fails, inspect vox.log. If the page fails to load, restart Start Lore.cmd. Use a shorter scene if memory is tight. Exports are limited to 15 minutes and a memory budget for track mixing.

The built-in Finn custom profile uses the locally designed synthetic reference saved in library/fablecast.wav. Select it from Voice to enter acting directions.

## Animation handoff

Each new export includes a standalone preview.html. Keep it beside mix.wav. Select any line to jump to its timing, listen at half speed or move by 40 milliseconds. The simple face shapes help check the cues. To adjust a boundary, pause, expand Correct a mouth cue, select a speaker, then choose Shorter or Longer. Save the corrected JSON and use it with the original audio. The HTML preview contains the original data. Load the revised JSON in the correction panel to check your edit.

Use auditions/Showcase.json with the editor's project import to reopen The Lighthouse with Finn. This project depends on the local library. Only the export folder needs to travel with the animation project.

## Directed performances

Choose **Hear examples** in Delivery to compare Finn and Luna on the same line in four deliveries. Try **Whisper**, **Shout**, or **Laugh** on any unlocked line. Natural keeps the existing engine and pace controls. Directed performances use VoxCPM2 locally, even for presets. The first preset take creates a local reference from a neutral sentence. Its timbre can differ from Kokoro, especially across extreme emotions.

Whisper uses a quiet direction and a breathier sound treatment. Shout changes the performance prompt, stresses punctuation and adds edge to the recorded voice. Finn and Luna each use a blend of their own neutral and urgent recordings for shouting. Luna uses a longer reference for whispering and laughing. Laugh adds a short chuckle to the spoken input unless already present. The original dialogue stays in the subtitles. Inspect mouth cues before using the laugh in a close-up. Specify the line's motivation in Direction. Use short sentences for the most control.

Render line produces another take. Use the radio button to select a take, or use the round play control to hear an alternative without changing the selection. Raw plays the untreated native WAV from library. Locked lines stay untouched. Files with .meta.json include the model, acting direction, random seed and runtime. Directed generation takes more memory and time than regular speech. The local installation does not call ElevenLabs.

## Keeping a character consistent

For a preset such as Luna, enable **Match the acting voice for natural lines** on each natural line before rendering. This uses VoxCPM2 for the whole performance. Finn and saved references use this engine automatically. The first take for Finn and Luna uses a tested seed per delivery. Render another take to get a variation. Select and lock the one you prefer.

Use **Compare** or **Check voice** beside a directed take to play the original and the performance. The comparison uses the original character reference even when the acting model gets an extended recording. The optional local [CAMPPlus model](https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx) lives at `models/campplus.onnx`. Lore flags cosine similarity under 0.40, clips shorter than 1.3 seconds, or missing scores. This threshold is a listening reminder. Changes in pitch, breath, words and duration can affect the score. Always listen before locking a take.

## Source checkout

The GitHub repository contains source only. A fresh clone requires a Python virtual environment with requirements.txt and separate local assets. Restore models, llama, lip, auditions and library from your own trusted installation before launching. Keep project JSON and recordings backed up separately.

This workstation uses Git hooks configured with `git config core.hooksPath .githooks`. Each commit on main pushes to Y3su/lore and verifies the remote revision. New clones require explicit hook setup and the same authenticated origin URL. Review staged changes and add new source paths to .gitignore individually. Use Conventional Commits. To disable automatic pushes locally run `git config --unset core.hooksPath`.

## Scream

Choose **Scream** under Delivery for a brief cry of alarm. Start with one short phrase and listen for dropped syllables. For a controlled warning use **Shout**. Both preserve the original script for captions. Scream adds irregular strain to louder vowels without transposing the recording.

On the configured PC, Luna's first reference combines three seconds of her neutral voice with a distressed performance she generated locally. This file stays in `library/lunascream.wav`. If the original-reference score falls below 0.40, Lore tries a second performance with a longer neutral reference when available, otherwise her ordinary shout reference, and selects the closer match. Budget up to two renders. Short clips under 1.3 seconds and unavailable scores need manual review. If the extended reference is absent, Lore uses the existing shout reference directly.

Use **Compare** or **Check voice** to hear the selected take beside the original. Similarity can favor calmer takes and cannot verify the words. Rerender for another reading if a line sounds too mild or strained.

Luna's Scream delivery adds a little roughness on stressed vowels. **Panic inhale** prepends a 0.28-second breath from her own locally generated performance when `library/lunagasp.wav` is installed. Turn it off on consecutive lines or where the shot has no room for a breath. Voice checks exclude the inhale. Review every reading for words, perceived age and emotional intensity.
