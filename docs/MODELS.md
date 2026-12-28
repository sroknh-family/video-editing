# Which Khmer models to use

Researched on 28 December 2026. "Published" numbers come from the model makers or other testers, not from tests here.

## Making a Khmer voice

**Recommended: VoxCPM2.** You describe the voice in words, such as "old male storyteller, deep and mysterious". Installed, and used by `tools/khmer_voice.py`.

Tested here with Krama reading the result back: scary 0.0%, funny-a 0.9% and funny-b 2.6% character mistakes. This checks that the words are clear, not that the voice sounds natural.

| Model | Khmer quality (published) | Control of style | Business use | Decision |
|---|---|---|---|---|
| **VoxCPM2** | 2.47% character mistakes, and rated usable by listening | Yes, describe the voice | Yes, Apache-2.0 | **Main voice** (5 GB, runs on this Mac) |
| Gemini 3.8 Flash TTS | Khmer is listed, no score found | Not checked here | Check Google's terms | Backup, needs an account and API key |
| edge-tts | Works here, but only two voices | Speed and pitch only | Unclear | Replaced by VoxCPM2 |
| Higgs TTS 3 | 8.28%, usable | Not checked | Paid licence | No |
| Meta MMS-TTS | 25.12%, correct but robotic | No | Not allowed | No |
| Fish Audio S2-Pro | 78.01%, broken in Khmer | Yes | Paid licence | No |
| OmniVoice | Khmer is tagged, no score found | Not checked | Model is non-commercial | No |

The percentages are from one independent test of 100 Khmer sentences. Its author warns that scores do not show which voice sounds best, so a person must listen.

## Reading Khmer speech for captions

| Model | Mistakes on the public FLEURS test (published) | Decision |
|---|---|---|
| Krama v3 | 5.19% | **Main caption model** (0.7 GB) |
| Sota-ASR-Khmer v4b | 5.64% | Close second |
| Tha-ASR | 12.57% | Replaced by Krama |
| Standard Whisper | 103.19% (large-v3) | Fails on Khmer |

Both were tested here on two clean generated voices and tied, at 1.0% and 2.0% character mistakes. On 25 seconds of each Facebook reference, Krama's text looked more accurate and it ran faster. There was no correct script to score that part.

Krama writes no spaces, and the tool gives times for each phrase, not each word.

## Sources

- https://github.com/NDarayut/khmer-tts-research
- https://huggingface.co/openbmb/VoxCPM2
- https://ai.google.dev/gemini-api/docs/speech-generation
- https://huggingface.co/k2-fsa/OmniVoice
- https://huggingface.co/Nukthean/krama-asr-khmer
- https://huggingface.co/Thareah/Tha-ASR
- https://huggingface.co/BuzzASR/khmer
