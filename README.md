# USPM Cartographer

A read-only map of your USPM code, built by Gemini CLI, shown in your browser.
No terminal, no installs (Python standard library only).

## Start in 3 steps

1. Unzip this folder anywhere, for example `C:\tools\uspm-cartographer`.
2. Double-click `start.bat`. Your browser opens the app.
3. Open **Settings**, set your codebase folder and each module's folder, then press **Save settings**.

Then pick a module (start with ULSD) and press **Build card**.

## What each view does

| View | What you get |
|---|---|
| Module card | The 4 questions: in, do, out, fail |
| Mind map | The module as clickable boxes. Boxes with + open up |
| System map | All module maps joined under USPM |
| Links | What flows between modules, and through which function |
| Ask | Any question, answered with file and line |
| Flashcards | Made from your cards and maps, no Gemini call |

## How to read the proof chips

- Green ✓ means the cited file and line exist in your code.
- Amber ⚠ means the app couldn't find it. Check that point yourself.

✓ only proves the line exists. It doesn't prove Gemini understood it, so open the code for anything important.

## Safety

- The app only reads files. Gemini is told never to edit or run anything.
- After your first run, check that nothing changed in your repo (for example, `git status` shows no changes).
- Everything runs on your PC at http://127.0.0.1:8765. Results are saved in the `output` folder.

## If something goes wrong

- **"Couldn't start Gemini CLI"**: put the full path to `gemini.cmd` in `config.json`, for example
  `"gemini_command": ["C:/Users/you/AppData/Roaming/npm/gemini.cmd"]`.
- **"No JSON in Gemini's answer"**: open the newest file in `output/logs` to see what Gemini said.
- **Gemini says it can't read files**: your Gemini CLI version may need extra permission settings. Bring the log file back to Claude.
- **Takes too long**: point the module at a smaller sub-folder, or raise `timeout_seconds` in `config.json`.

## Tuning

The prompts live in the `prompts` folder as plain text. Edit them to change what Gemini looks for.
