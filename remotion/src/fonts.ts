import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

// Channel fonts (same as the Shorts pipeline in pipeline/sk/core.py), vendored in public/fonts (SIL OFL)
// so renders never depend on Google Fonts being reachable.
export const DISPLAY = 'Anton'; // big headlines and the verdict stamp
export const TITLE = 'Poppins'; // body text, labels, captions
export const MONO = 'JetBrains Mono'; // numbers and source tags

loadFont({family: DISPLAY, url: staticFile('fonts/Anton-Regular.ttf'), weight: '400'});
loadFont({family: TITLE, url: staticFile('fonts/Poppins-SemiBold.ttf'), weight: '600'});
loadFont({family: TITLE, url: staticFile('fonts/Poppins-ExtraBold.ttf'), weight: '700'});
for (const w of ['400', '700']) {
  loadFont({family: MONO, url: staticFile(`fonts/jetbrains-mono-latin-${w}-normal.woff2`), weight: w});
}
