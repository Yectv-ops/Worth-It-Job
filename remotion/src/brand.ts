// Worth It Job brand ("noir" theme, CLAUDE.md "Channel brief"): black backgrounds, electric yellow, orange, red.
// Change colours here only. Same accents as pipeline/sk/core.py THEMES["noir"].
export const C = {
  bg: '#0B0B0D', // background
  panel: '#17171C', // cards, empty bar track
  fg: '#F5F3EC', // text
  accent: '#FFD600', // electric yellow (YEL): key numbers
  gold: '#FF7A00', // orange (GOLD): highlights, profit / owner's pay
  red: '#FF4848', // costs, warnings, NOT WORTH IT
  ok: '#2ECC71', // WORTH IT stamp only
  s1: '#FFB000',
  s2: '#C9A227',
  s3: '#8A8F98',
};

// Order used for consecutive slices of a "where every $100 goes" bar. Profit / pay slices use gold.
export const SLICE_COLORS = [C.accent, C.s1, C.red, C.s3, C.s2, '#5B6270'];

export const VERDICT = {
  worth_it: {text: 'WORTH IT ✓', color: C.ok, penny: 'penny/penny_happy.png'},
  not_worth_it: {text: 'NOT WORTH IT ✗', color: C.red, penny: 'penny/penny_shocked.png'},
  only_if: {text: 'ONLY IF…', color: C.accent, penny: 'penny/penny_doubtful.png'},
} as const;

export const FPS = 30;
export const LONG = {width: 1920, height: 1080};
export const SHORT = {width: 1080, height: 1920};
export const THUMB = {width: 1280, height: 720};
