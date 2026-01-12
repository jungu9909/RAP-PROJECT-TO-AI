# Copilot Logger — Local VS Code helper

This extension provides a simple `Start Session` command which opens an input prompt repeatedly. Press Enter to save the message into `.specstory/YYYY-MM/YYYY-MM-DD.md`. Press Esc to stop the session.

How to use

- Open the workspace root in VS Code.
- Open the Command Palette (F1) and run `Copilot Logger: Start Session (Enter to submit, Esc to stop)`.
- Type a message and press Enter — it will be appended to today's file under `.specstory/`.

### Keyboard shortcuts / quick save

The extension provides two convenience commands to save text quickly:

- `Copilot Logger: Save Selection to SpecStory` — saves the current editor selection (or whole document if nothing selected) to today's `.specstory` file.
- `Copilot Logger: Save Clipboard to SpecStory` — saves clipboard text to today's file.

Default keybindings (can be changed in VS Code keybindings):

- `Ctrl+Alt+S` → Save Selection
- `Ctrl+Alt+C` → Save Clipboard

Build

```bash
cd extensions/copilot-logger
npm install
npm run compile
```

Run in Extension Development Host: press F5 in VS Code.
