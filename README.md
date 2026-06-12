# TinyTask Clone - Python Macro Automation Tool

A feature-complete clone of TinyTask, a lightweight macro automation tool that records and plays back keyboard and mouse actions.

## Features

✅ **Record Macros**
- Record mouse movements, clicks, and scrolls
- Record keyboard inputs
- Real-time recording with elapsed time display

✅ **Playback Options**
- Play recorded macros with a single click
- Adjustable playback speed (0.5x to 100x)
- Loop/repeat functionality
- Continuous playback mode

✅ **Save & Load**
- Save macros as .rec files (TinyTask format)
- Load previously saved macros
- Auto-saved metadata (duration, action count)

✅ **User Interface**
- Minimalist design matching TinyTask
- Always-on-top floating window
- Intuitive toolbar with icon buttons
- Real-time timer display

✅ **Settings**
- Customize playback speed
- Set repeat count
- Recording hotkeys (customizable)
- Playback hotkeys (customizable)

## Installation

1. Install Python 3.7+
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Application
```bash
python gui.py
```

### Basic Workflow

1. **Record a Macro**
   - Click the **Record** button (red circle icon)
   - Perform the actions you want to automate
   - Click **Record** again to stop
   - The timer shows elapsed time

2. **Save the Macro**
   - Click **Save** button
   - Enter a name for your macro
   - Macro is saved as `.rec` file

3. **Play a Macro**
   - Click **Play** button
   - The recorded actions are replayed
   - Playback respects timing between actions

4. **Adjust Settings**
   - Click **Settings** (gear icon) to adjust:
     - Playback speed (1x, 2x, 100x, etc.)
     - Repeat count (1-100 times)
     - Other options

## GUI Components

### Toolbar Buttons

| Button | Function |
|--------|----------|
| 📂 Open | Load a saved macro |
| 💾 Save | Save current macro |
| ● *Rec* | Start/stop recording |
| ▶ Play | Playback macro |
| ⬇ .exe | Export macro |
| 🔧 Pre | Open preferences/settings |
| ☰ Menu | Show main menu |

### Menu Options

- **Play Speed**: 1x, 2x, 4x, 100x, 0.5x, or custom
- **Repeat Count**: Adjustable from 1-100
- **Continuous Playback**: Loop infinitely
- **Hotkeys**: Set custom recording/playback hotkeys
- **Always on Top**: Window stays above others
- **About**: Version and feature information

## File Format

Macros are saved as `.rec` files in JSON format:

```json
{
  "name": "macro_name",
  "description": "",
  "created_at": "2024-01-15T10:30:00",
  "action_count": 42,
  "duration": 15.5,
  "actions": [
    {
      "action_type": "mouse_move",
      "timestamp": 0.1,
      "data": {"x": 100, "y": 200}
    },
    {
      "action_type": "mouse_click",
      "timestamp": 0.5,
      "data": {"x": 100, "y": 200, "button": "Button.left"}
    },
    ...
  ]
}
```

## Actions Supported

- **Mouse Move**: Record cursor position
- **Mouse Click**: Record left/right clicks
- **Mouse Scroll**: Record scroll events
- **Key Press**: Record any keyboard key press
- **Key Release**: Record key releases

## Hotkeys (Customizable)

- **F6**: Start/stop recording
- **F7**: Play macro

## Advanced Features

### Custom Playback Speed
- Set any custom speed multiplier
- 0.5x = half speed (slower)
- 1.0x = normal speed
- 100x = 100x faster

### Export Formats
- **.rec**: Native format (JSON-based)
- **.exe**: Standalone executable (requires PyInstaller)

### Macro Management
- List all saved macros with duration
- Load/overwrite existing macros
- Delete macros from disk
- Rename macros

## Troubleshooting

### "pynput module not found"
```bash
pip install pynput
```

### Recording not capturing actions
- Ensure the application has necessary permissions
- Try running as administrator
- Check that no other macro software is running

### Playback not working
- Verify macro file exists and is valid
- Check playback speed setting
- Ensure target application is in focus

## Architecture

```
├── macro_recorder.py     # Core recording/playback engine
│   ├── MacroRecorder     # Records mouse/keyboard
│   ├── MacroPlayer       # Replays actions
│   ├── MacroManager      # File management
│   └── MacroAction       # Action data class
├── gui.py                # tkinter GUI
│   └── TinyTaskGUI       # Main window
├── macros/               # Saved macros folder
└── requirements.txt      # Dependencies
```

## Performance

- **Lightweight**: Minimal CPU/memory usage
- **Responsive**: UI updates in real-time
- **Portable**: Single Python executable
- **Fast Playback**: Can run at up to 100x speed

## Limitations

- Currently works on Windows/Linux/Mac (pynput supports all)
- No built-in macro editor (text-based only)
- No conditional logic or branching
- No mouse position tracking visualization

## Future Enhancements

- [ ] Global hotkeys registration
- [ ] Macro editor GUI
- [ ] Conditional branches
- [ ] Image recognition
- [ ] Multi-monitor support
- [ ] Macro scheduling
- [ ] Cloud backup

## License

MIT License - Feel free to use and modify!

## Contributing

Contributions welcome! Feel free to submit issues and pull requests.

## Credits

Inspired by the original [TinyTask](https://tinytask.net) by Jonathan Boccara.
