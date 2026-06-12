import json
import os
import threading
import time
from datetime import datetime
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

try:
    from pynput import mouse, keyboard
    from pynput.mouse import Button, Controller as MouseController
    from pynput.keyboard import Controller as KeyboardController, Key
except ImportError:
    raise ImportError("Please install pynput: pip install pynput")


class ActionType(Enum):
    """Types of actions that can be recorded"""
    MOUSE_MOVE = "mouse_move"
    MOUSE_CLICK = "mouse_click"
    MOUSE_RELEASE = "mouse_release"
    MOUSE_SCROLL = "mouse_scroll"
    KEY_PRESS = "key_press"
    KEY_RELEASE = "key_release"
    PAUSE = "pause"


@dataclass
class MacroAction:
    """Represents a single macro action"""
    action_type: str
    timestamp: float
    data: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'MacroAction':
        return MacroAction(
            action_type=data['action_type'],
            timestamp=data['timestamp'],
            data=data['data']
        )


class MacroRecorder:
    """Records keyboard and mouse actions"""

    def __init__(self):
        self.actions: List[MacroAction] = []
        self.is_recording = False
        self.start_time = None
        self.mouse_listener = None
        self.keyboard_listener = None
        self.on_action_callback = None
        self.last_mouse_pos = (0, 0)

    def start_recording(self):
        """Start recording user actions"""
        if self.is_recording:
            return

        self.actions = []
        self.is_recording = True
        self.start_time = time.time()

        self.mouse_listener = mouse.Listener(
            on_move=self._on_mouse_move,
            on_click=self._on_mouse_click,
            on_scroll=self._on_mouse_scroll
        )
        self.mouse_listener.start()

        self.keyboard_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self.keyboard_listener.start()

    def stop_recording(self) -> List[MacroAction]:
        """Stop recording and return recorded actions"""
        if not self.is_recording:
            return self.actions

        self.is_recording = False

        if self.mouse_listener:
            self.mouse_listener.stop()
        if self.keyboard_listener:
            self.keyboard_listener.stop()

        return self.actions

    def _get_elapsed_time(self) -> float:
        """Get time elapsed since recording started"""
        if self.start_time is None:
            return 0
        return time.time() - self.start_time

    def _on_mouse_move(self, x: int, y: int):
        """Record mouse movement (filtered to avoid spam)"""
        if not self.is_recording:
            return

        # Only record if moved more than 5 pixels
        if abs(x - self.last_mouse_pos[0]) > 5 or abs(y - self.last_mouse_pos[1]) > 5:
            action = MacroAction(
                action_type=ActionType.MOUSE_MOVE.value,
                timestamp=self._get_elapsed_time(),
                data={"x": x, "y": y}
            )
            self.actions.append(action)
            self.last_mouse_pos = (x, y)
            if self.on_action_callback:
                self.on_action_callback(action)

    def _on_mouse_click(self, x: int, y: int, button: Button, pressed: bool):
        """Record mouse click"""
        if not self.is_recording:
            return

        action_type = ActionType.MOUSE_CLICK.value if pressed else ActionType.MOUSE_RELEASE.value
        button_str = button.name if hasattr(button, 'name') else str(button)
        
        action = MacroAction(
            action_type=action_type,
            timestamp=self._get_elapsed_time(),
            data={"x": x, "y": y, "button": button_str}
        )
        self.actions.append(action)
        if self.on_action_callback:
            self.on_action_callback(action)

    def _on_mouse_scroll(self, x: int, y: int, dx: int, dy: int):
        """Record mouse scroll"""
        if not self.is_recording:
            return

        action = MacroAction(
            action_type=ActionType.MOUSE_SCROLL.value,
            timestamp=self._get_elapsed_time(),
            data={"x": x, "y": y, "dx": dx, "dy": dy}
        )
        self.actions.append(action)
        if self.on_action_callback:
            self.on_action_callback(action)

    def _on_key_press(self, key):
        """Record key press"""
        if not self.is_recording:
            return

        try:
            key_str = key.char if hasattr(key, 'char') else str(key)
        except:
            key_str = str(key)

        action = MacroAction(
            action_type=ActionType.KEY_PRESS.value,
            timestamp=self._get_elapsed_time(),
            data={"key": key_str}
        )
        self.actions.append(action)
        if self.on_action_callback:
            self.on_action_callback(action)

    def _on_key_release(self, key):
        """Record key release"""
        if not self.is_recording:
            return

        try:
            key_str = key.char if hasattr(key, 'char') else str(key)
        except:
            key_str = str(key)

        action = MacroAction(
            action_type=ActionType.KEY_RELEASE.value,
            timestamp=self._get_elapsed_time(),
            data={"key": key_str}
        )
        self.actions.append(action)
        if self.on_action_callback:
            self.on_action_callback(action)


class MacroPlayer:
    """Plays back recorded macros"""

    def __init__(self):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.is_playing = False
        self.should_stop = False
        self.on_progress = None

    def play(self, actions: List[MacroAction], speed: float = 1.0, 
             loop_count: int = 1, on_progress_callback=None):
        """Play recorded actions"""
        if not actions:
            return

        self.is_playing = True
        self.should_stop = False
        self.on_progress = on_progress_callback
        current_loop = 0

        try:
            while not self.should_stop:
                if loop_count > 0 and current_loop >= loop_count:
                    break

                for i, action in enumerate(actions):
                    if self.should_stop:
                        break

                    # Calculate wait time between actions
                    if i > 0:
                        wait_time = (action.timestamp - actions[i-1].timestamp) / speed
                        if wait_time > 0:
                            time.sleep(wait_time)

                    self._execute_action(action)

                    if on_progress_callback:
                        progress = (i + 1) / len(actions)
                        on_progress_callback(progress, current_loop + 1)

                current_loop += 1
        finally:
            self.is_playing = False

    def stop_playback(self):
        """Stop current playback"""
        self.should_stop = True

    def _execute_action(self, action: MacroAction):
        """Execute a single macro action"""
        try:
            if action.action_type == ActionType.MOUSE_MOVE.value:
                self.mouse.position = (action.data['x'], action.data['y'])

            elif action.action_type == ActionType.MOUSE_CLICK.value:
                button_name = action.data.get('button', 'Button.left')
                button = Button.left if 'left' in button_name.lower() else Button.right
                self.mouse.click(button)

            elif action.action_type == ActionType.MOUSE_SCROLL.value:
                dy = action.data.get('dy', 0)
                if dy != 0:
                    self.mouse.scroll(0, dy)

            elif action.action_type == ActionType.KEY_PRESS.value:
                self._press_key(action.data['key'])

            elif action.action_type == ActionType.KEY_RELEASE.value:
                self._release_key(action.data['key'])
        except Exception as e:
            pass

    def _press_key(self, key_str: str):
        """Press a key"""
        try:
            if len(key_str) == 1:
                self.keyboard.press(key_str)
            else:
                special_keys = {
                    "Key.enter": Key.enter, "Key.space": Key.space,
                    "Key.backspace": Key.backspace, "Key.delete": Key.delete,
                    "Key.tab": Key.tab, "Key.shift": Key.shift,
                    "Key.ctrl": Key.ctrl, "Key.cmd": Key.cmd,
                    "Key.alt": Key.alt, "Key.esc": Key.esc,
                    "Key.up": Key.up, "Key.down": Key.down,
                    "Key.left": Key.left, "Key.right": Key.right,
                }
                key = special_keys.get(key_str, key_str)
                self.keyboard.press(key)
        except:
            pass

    def _release_key(self, key_str: str):
        """Release a key"""
        try:
            if len(key_str) == 1:
                self.keyboard.release(key_str)
            else:
                special_keys = {
                    "Key.enter": Key.enter, "Key.space": Key.space,
                    "Key.backspace": Key.backspace, "Key.delete": Key.delete,
                    "Key.tab": Key.tab, "Key.shift": Key.shift,
                    "Key.ctrl": Key.ctrl, "Key.cmd": Key.cmd,
                    "Key.alt": Key.alt, "Key.esc": Key.esc,
                    "Key.up": Key.up, "Key.down": Key.down,
                    "Key.left": Key.left, "Key.right": Key.right,
                }
                key = special_keys.get(key_str, key_str)
                self.keyboard.release(key)
        except:
            pass


class MacroManager:
    """Manages macro storage and retrieval"""

    def __init__(self, save_dir: str = "macros"):
        self.save_dir = save_dir
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    def save_macro(self, name: str, actions: List[MacroAction], 
                   description: str = "") -> str:
        """Save a macro to file"""
        filename = f"{name}.rec"
        filepath = os.path.join(self.save_dir, filename)

        macro_data = {
            "name": name,
            "description": description,
            "created_at": datetime.now().isoformat(),
            "action_count": len(actions),
            "duration": actions[-1].timestamp if actions else 0,
            "actions": [action.to_dict() for action in actions]
        }

        with open(filepath, 'w') as f:
            json.dump(macro_data, f, indent=2)

        return filepath

    def load_macro(self, name: str) -> Tuple[List[MacroAction], Dict[str, Any]]:
        """Load a macro from file"""
        for ext in ['.rec', '.json']:
            filename = f"{name}{ext}"
            filepath = os.path.join(self.save_dir, filename)

            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    macro_data = json.load(f)

                actions = [MacroAction.from_dict(action) for action in macro_data['actions']]
                metadata = {
                    "name": macro_data['name'],
                    "description": macro_data['description'],
                    "created_at": macro_data['created_at'],
                    "action_count": macro_data['action_count'],
                    "duration": macro_data.get('duration', 0)
                }
                return actions, metadata

        raise FileNotFoundError(f"Macro file not found: {name}")

    def list_macros(self) -> List[Dict[str, Any]]:
        """List all saved macros"""
        macros = []
        for filename in os.listdir(self.save_dir):
            if filename.endswith('.rec') or filename.endswith('.json'):
                filepath = os.path.join(self.save_dir, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                        macros.append({
                            "name": data['name'],
                            "description": data['description'],
                            "created_at": data['created_at'],
                            "action_count": data['action_count'],
                            "duration": data.get('duration', 0),
                            "filename": filename
                        })
                except:
                    pass
        return sorted(macros, key=lambda x: x['created_at'], reverse=True)

    def delete_macro(self, name: str):
        """Delete a macro file"""
        for ext in ['.rec', '.json']:
            filename = f"{name}{ext}"
            filepath = os.path.join(self.save_dir, filename)
            if os.path.exists(filepath):
                os.remove(filepath)

    def get_macro_duration_str(self, duration: float) -> str:
        """Convert duration to readable format"""
        minutes = int(duration // 60)
        seconds = int(duration % 60)
        return f"{minutes:02d}:{seconds:02d}"
