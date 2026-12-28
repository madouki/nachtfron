import { defineConfig } from '@playwright/test';

const PORT = 8123;
export default defineConfig({
  testDir: '.',
  timeout: 240_000,
  workers: 1, // ohne Grafikkarte rechnet der Prozessor das Bild, parallel wird alles langsamer
  reporter: [['list']],
  use: {
    baseURL: `http://localhost:${PORT}/`,
    viewport: { width: 960, height: 540 },
    trace: 'off',
    launchOptions: { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--mute-audio'] },
  },
  webServer: { command: `python3 -m http.server ${PORT} --directory ..`, port: PORT, reuseExistingServer: true, stdout: 'ignore', stderr: 'ignore' },
});
