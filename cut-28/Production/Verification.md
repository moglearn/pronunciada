# Cut 28 · Delivery checks

## The explanation

> When you say a word, Pronunciada scores each sound.

Two Charon takes supply the two halves of the sentence. Both play at the original speed. The pause after “word” lasts about 0.41 seconds. The first syllable begins at 9.99 seconds as the product title appears. The last syllable ends at about 13.38 seconds, leaving 0.67 seconds before the Spanish example.

The new [take](../Film/assets/voice/Charon/detail.flac) runs 3.622 seconds, including its short lead and tail. The previous take ran 3.367 seconds. Only the third entry in the [timed script](../Edit/Voiceover.csv) and the sixth [English caption](../Premiere/Pronunciada.srt) changed. I listened to the full HD soundtrack and checked the line again in the 4K, GitHub and LinkedIn exports. The LinkedIn check used a mono simulation of a small speaker.

## Picture and sound

- SHA-256 checks matched the [encoded pictures](Picture.json) in all five versions to Cut 27. Each runs exactly 66 seconds at 60 fps. Both passes through the [delivery tests](Delivery.json) decoded all 3,960 frames of each export. The chapter list, covers, preview loop and metric table also match.
- The other thirteen voice files, original score, effects and speech examples matched byte for byte before mastering. The isolated score and the music edition’s audio stream also matched. The master limiter responds to the new voice. Outside 9.80–13.76 seconds the difference between the lossless mixes peaked at −126.43 dBFS.
- The stereo master and its mono fold measured −15.0 LUFS. The four edit stems sum to the master with a peak residual of −132.45 dBFS. In eleven windows from each narrated MP4, cross-correlation with the lossless master showed zero samples of offset. The HD and 4K versions share identical encoded audio. See the [audio measurements](Audio.json).
- The HD and 4K masters carry optional English subtitles. Use the [SRT](../Premiere/Pronunciada.srt) or [WebVTT](../Premiere/Pronunciada.vtt) for uploads that accept separate captions.

## Editing and review

The XML and OTIO sequences both contain twenty picture cuts, twenty markers and four stereo tracks. Each runs exactly 3,960 frames. Interchange checks used OpenTimelineIO. Import into a desktop editor remains untested.
