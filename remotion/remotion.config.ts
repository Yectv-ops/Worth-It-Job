import fs from 'node:fs';
import {Config} from '@remotion/cli/config';

// Software GL so 3D scenes render on headless cloud machines.
Config.setChromiumOpenGlRenderer('swangle');
Config.setVideoImageFormat('jpeg');
Config.setConcurrency(Number(process.env.REMOTION_CONCURRENCY ?? 2));

// Claude Code cloud machines cannot download Remotion's browser; use the pre-installed Chromium.
const local = process.env.REMOTION_BROWSER ?? '/opt/pw-browsers/chromium_headless_shell';
if (fs.existsSync(local)) Config.setBrowserExecutable(local);
