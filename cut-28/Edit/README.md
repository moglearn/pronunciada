# One Missing L · Edit

Open **Pronunciada.xml** in an editor that imports Final Cut Pro 7 XML, or use **Pronunciada.otio** with an OpenTimelineIO-compatible editor. The timeline runs from frame 0 through frame 3959 at 60 fps, non-drop. The one video track has 20 scene cuts and markers. The four audio tracks start together at zero.

Keep the media and **cut_clock.py** beside the timeline. If an editor requests absolute paths, run `python3 Relink.py --absolute` from this directory and open the generated **Pronunciada-local.xml**. The original portable timeline stays in place.

| Track | Contents |
| --- | --- |
| Narration.wav | Charon, with 14 individually editable passages |
| Recordings.wav | English learner, replay, three language excerpts and the final reference voice |
| Music.wav | Stereo score with space for the narration |
| Sound-design.wav | Clicks, transitions, keyboard and accents |

Each WAV runs 66 seconds at 48 kHz, 24-bit stereo. Set all four tracks to unity gain, with stereo routing intact. Use only the picture from the MP4 when mixing the four tracks. The MP4 includes the complete soundtrack for review, and **Pronunciada-Mix.wav** is the lossless reference. Playing either reference alongside the four tracks will double the mix.

**Voiceover.csv** gives exact starts, durations, copy and dry take paths. **Chapters.csv** maps the picture cuts to the Python scene files in the separate source package. **Pronunciada.srt** is the optional English caption file.

## Recording credits

English speech from [speechocean762](https://openslr.org/101/), Zhang et al. (2021). Spanish, Japanese and Korean speech from [Google FLEURS](https://huggingface.co/datasets/google/fleurs), Conneau et al. (2022). The [Pronunciada samples](https://pronunciada.dev/samples/) were trimmed, resampled, equalized, noise-reduced and mixed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Google Gemini 3.8 Flash TTS generated Charon’s narration and Achird’s final reference word.
