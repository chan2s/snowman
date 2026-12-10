/**
 * Lyric timeline.
 *
 * Edit `text`, `startTime` and `endTime` below. Times are seconds of elapsed
 * time, counted automatically from the moment the page loads. There is no
 * audio file and no playback state: a lyric is on screen while
 *
 *     startTime <= elapsed < endTime
 *
 * Keep entries ordered and non-overlapping for a predictable sequence. If two
 * entries do overlap, the one with the later `startTime` wins.
 *
 * These are public-domain placeholder lines ("Jingle Bells", 1857) with
 * arbitrary timings; replace them with the real lyrics and real timings.
 */

export const lyrics = [
  { text: 'Just one ticket out of your heavy gaze', startTime: 1.0, endTime: 4.0 },
  { text: 'I want one ticket off of your carousel', startTime: 4.8, endTime: 9.0 },
  { text: "I want one ticket out of your heavy gaze", startTime: 9.5, endTime: 12.6 },
  { text: 'I want one ticket off of your carousel', startTime: 13.0, endTime: 16.6 },
  { text: 'But you should know that I die slow', startTime: 17.4, endTime: 21.0 },
  { text: 'Running through the halls of your haunted home', startTime: 22.0, endTime: 29.0 },
  // { text: 'What fun it is to ride and sing', startTime: 22.5, endTime: 26.0 },
  // { text: 'A sleighing song tonight', startTime: 26.5, endTime: 30.0 },
];
