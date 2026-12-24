# Recommender Ideas

Ideas to use when building the song4u recommender.

## Listening signals (implicit feedback)
- `backbtn`: going back to a song is a strong "I like this" signal, so give it extra weight.
  - Watch for noise: going back and then quickly skipping again is probably a mistake, not a replay.
- `clickrow` with shuffle off: I chose this song directly, a strong signal.
- `trackdone` on shuffle: weaker signal; it just happened to come on.
- Quick `fwdbtn` (skip within a few seconds): negative signal.
- `ms_played` vs. song length: how much of the song I actually listened to.
- Logger plays have no real listen time, so estimate it from the gap until the next play
  started, capped at the song's length. Marked as an estimate (`listened_is_estimate = 1`)
  so it can be weighted less than real export data.
- Skip bursts (several 0 ms plays in a row): don't count each one as a strong negative,
  since it's more about my mood ("nothing sounds good") than the songs.
  - The song that ends a skip burst may be a strong positive: it's what I settled on.

## Artist grade
- Track skips and replays per artist.
- Treat featured artists separately from the main artist. If I skip songs with a certain
  feature, recommend fewer of their songs, but songs they're featured on could still be fine.

## Data notes
- Keep all plays, even very short ones. Filter during analysis, not storage.
- Queued songs aren't marked separately in the export (they show as `trackdone`/`fwdbtn`).