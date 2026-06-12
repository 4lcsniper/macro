import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import threading
import time
from macro_recorder import MacroRecorder, MacroPlayer, MacroManager, MacroAction


class TinyTaskGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("REC - TinyTask Clone")
        self.root.geometry("400x150")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f0f0")
        
        # Make window stay on top
        self.root.attributes('-topmost', True)
        
        self.recorder = MacroRecorder()
        self.player = MacroPlayer()
        self.manager = MacroManager()
        
        self.is_recording = False
        self.recording_start_time = None
        self.current_macro = None
        self.current_macro_actions = []
        self.play_speed = 1.0
        self.loop_count = 1
        
        self.setup_ui()
        self.update_timer()
        
    def setup_ui(self):
        """Setup the GUI interface"""
        # Title bar with time display
        title_frame = tk.Frame(self.root, bg="#f0f0f0")
        title_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.time_label = tk.Label(title_frame, text="REC 00:00", font=("Arial", 10, "bold"), bg="#f0f0f0")
        self.time_label.pack(side=tk.LEFT)
        
        # Minimize, maximize, close buttons
        btn_frame = tk.Frame(title_frame, bg="#f0f0f0")
        btn_frame.pack(side=tk.RIGHT)
        
        tk.Button(btn_frame, text="\u2212", width=2, height=1, command=self.root.iconify).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="\u25a1", width=2, height=1, command=self.toggle_window_size).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="\u2715", width=2, height=1, bg="#ff3333", fg="white", command=self.root.quit).pack(side=tk.LEFT, padx=2)
        
        # Toolbar with icons
        toolbar = tk.Frame(self.root, bg="#f0f0f0", relief=tk.SUNKEN, bd=1)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        # Open button
        self.open_btn = tk.Button(toolbar, text="\ud83d\udcc2\nOpen", font=("Arial", 8), width=6, height=3,
                                  command=self.open_macro, bg="white", relief=tk.RAISED, bd=1)
        self.open_btn.pack(side=tk.LEFT, padx=2)
        
        # Save button
        self.save_btn = tk.Button(toolbar, text="\ud83d\udcbe\nSave", font=("Arial", 8), width=6, height=3,
                                  command=self.save_macro, bg="white", relief=tk.RAISED, bd=1)
        self.save_btn.pack(side=tk.LEFT, padx=2)
        
        # Record button
        self.record_btn = tk.Button(toolbar, text="\u26ab\n*Rec*", font=("Arial", 8, "bold"), width=6, height=3,
                                    command=self.toggle_record, bg="white", relief=tk.RAISED, bd=1)
        self.record_btn.pack(side=tk.LEFT, padx=2)
        
        # Play button
        self.play_btn = tk.Button(toolbar, text="\u25b6\nPlay", font=("Arial", 8), width=6, height=3,
                                  command=self.play_macro, bg="white", relief=tk.RAISED, bd=1)
        self.play_btn.pack(side=tk.LEFT, padx=2)
        
        # Download button
        self.download_btn = tk.Button(toolbar, text="\u2b07\n.exe", font=("Arial", 8), width=6, height=3,
                                      command=self.show_export_menu, bg="white", relief=tk.RAISED, bd=1)
        self.download_btn.pack(side=tk.LEFT, padx=2)
        
        # Preferences button
        self.pref_btn = tk.Button(toolbar, text="\ud83d\udd27\nPre", font=("Arial", 8), width=6, height=3,
                                  command=self.show_settings, bg="white", relief=tk.RAISED, bd=1)
        self.pref_btn.pack(side=tk.LEFT, padx=2)
        
        # Menu button (hamburger)
        self.menu_btn = tk.Button(toolbar, text="\u2630\nMenu", font=("Arial", 8), width=6, height=3,
                                  command=self.show_menu, bg="white", relief=tk.RAISED, bd=1)
        self.menu_btn.pack(side=tk.LEFT, padx=2)
    
    def update_timer(self):
        """Update the timer display"""
        if self.is_recording:
            elapsed = time.time() - self.recording_start_time
            minutes = int(elapsed) // 60
            seconds = int(elapsed) % 60
            self.time_label.config(text=f"REC {minutes:02d}:{seconds:02d}")
        else:
            total_time = 0
            if self.current_macro_actions:
                total_time = self.current_macro_actions[-1].timestamp
            minutes = int(total_time) // 60
            seconds = int(total_time) % 60
            self.time_label.config(text=f"REC {minutes:02d}:{seconds:02d}")
        
        self.root.after(100, self.update_timer)
    
    def toggle_record(self):
        """Toggle recording on/off"""
        if not self.is_recording:
            self.is_recording = True
            self.recording_start_time = time.time()
            self.recorder.start_recording()
            self.record_btn.config(bg="#ff0000", fg="white", text="\u26ab\n*Rec*")
            self.play_btn.config(state=tk.DISABLED)
            self.open_btn.config(state=tk.DISABLED)
        else:
            self.is_recording = False
            actions = self.recorder.stop_recording()
            self.current_macro_actions = actions
            self.record_btn.config(bg="white", text="\u26ab\n*Rec*")
            self.play_btn.config(state=tk.NORMAL)
            self.open_btn.config(state=tk.NORMAL)
            messagebox.showinfo("Recording Complete", f"Recorded {len(actions)} actions")
    
    def save_macro(self):
        """Save the current macro"""
        if not self.current_macro_actions:
            messagebox.showwarning("No Macro", "Record a macro first!")
            return
        
        name = simpledialog.askstring("Save Macro", "Enter macro name:")
        if name:
            try:
                self.manager.save_macro(name, self.current_macro_actions, "")
                messagebox.showinfo("Success", f"Macro '{name}' saved!")
                self.current_macro = name
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save: {str(e)}")
    
    def open_macro(self):
        """Open a saved macro"""
        macros = self.manager.list_macros()
        if not macros:
            messagebox.showinfo("No Macros", "No saved macros found!")
            return
        
        # Create selection window
        select_window = tk.Toplevel(self.root)
        select_window.title("Open Macro")
        select_window.geometry("300x400")
        select_window.transient(self.root)
        select_window.grab_set()
        
        # Listbox with macros
        listbox = tk.Listbox(select_window, font=("Arial", 10))
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        macro_names = []
        for macro in macros:
            display_text = f"{macro['name']} ({self.manager.get_macro_duration_str(macro['duration'])})"
            listbox.insert(tk.END, display_text)
            macro_names.append(macro['name'])
        
        def load_selected():
            selection = listbox.curselection()
            if selection:
                name = macro_names[selection[0]]
                try:
                    actions, metadata = self.manager.load_macro(name)
                    self.current_macro_actions = actions
                    self.current_macro = name
                    select_window.destroy()
                    messagebox.showinfo("Loaded", f"Macro '{name}' loaded!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to load: {str(e)}")
        
        tk.Button(select_window, text="Load", command=load_selected).pack(pady=5)
    
    def play_macro(self):
        """Play the current macro"""
        if not self.current_macro_actions:
            messagebox.showwarning("No Macro", "Load or record a macro first!")
            return
        
        self.play_btn.config(state=tk.DISABLED)
        
        def play_thread():
            try:
                self.player.play(
                    self.current_macro_actions,
                    speed=self.play_speed,
                    loop_count=self.loop_count
                )
            except Exception as e:
                messagebox.showerror("Error", f"Playback error: {str(e)}")
            finally:
                self.play_btn.config(state=tk.NORMAL)
        
        thread = threading.Thread(target=play_thread, daemon=True)
        thread.start()
    
    def show_settings(self):
        """Show settings menu"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("350x300")
        settings_window.transient(self.root)
        settings_window.grab_set()
        settings_window.configure(bg="#f0f0f0")
        
        tk.Label(settings_window, text="Play Speed:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor=tk.W, padx=20, pady=(10, 5))
        
        speed_var = tk.DoubleVar(value=self.play_speed)
        speeds = [
            ("1x (original)", 1.0),
            ("2x faster", 2.0),
            ("4x faster", 4.0),
            ("100x faster", 100.0),
            ("0.5x slower", 0.5)
        ]
        
        for text, speed in speeds:
            tk.Radiobutton(settings_window, text=text, variable=speed_var,
                          value=speed, command=lambda s=speed: setattr(self, 'play_speed', s),
                          bg="#f0f0f0").pack(anchor=tk.W, padx=40)
        
        tk.Label(settings_window, text="Repeat Count:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor=tk.W, padx=20, pady=(10, 5))
        
        repeat_var = tk.IntVar(value=self.loop_count)
        tk.Scale(settings_window, from_=1, to=100, orient=tk.HORIZONTAL, variable=repeat_var,
                command=lambda x: setattr(self, 'loop_count', int(x)), bg="#f0f0f0").pack(fill=tk.X, padx=40, pady=5)
        
        tk.Button(settings_window, text="Close", command=settings_window.destroy).pack(pady=10)
    
    def show_menu(self):
        """Show main menu"""
        menu_window = tk.Toplevel(self.root)
        menu_window.title("TinyTask Menu")
        menu_window.geometry("300x400")
        menu_window.transient(self.root)
        menu_window.grab_set()
        menu_window.configure(bg="#f0f0f0")
        
        options = [
            ("\u25b6 Play Speed", self.show_speed_menu),
            ("\ud83d\udd01 Set Repeat Count...", self.show_repeat_menu),
            ("\ud83d\udccb Continuous Playback", lambda: messagebox.showinfo("Info", "Enable for infinite loop playback")),
            ("\ud83c\udf99\ufe0f Recording Hotkey", lambda: messagebox.showinfo("Info", "Press F6 to start/stop recording")),
            ("\u25b6 Playback Hotkey", lambda: messagebox.showinfo("Info", "Press F7 to play macro")),
            ("\ud83d\udccb Always on Top", lambda: messagebox.showinfo("Info", "Window is always on top")),
            ("\ud83c\udfa8 Use Custom Toolbar", lambda: messagebox.showinfo("Info", "Custom toolbar support")),
            ("\u2713 Use Default Toolbar", lambda: messagebox.showinfo("Info", "Using default toolbar")),
            ("\ud83c\udf10 TinyTask Website", lambda: messagebox.showinfo("Info", "Visit tinytask.net")),
            ("\u2139\ufe0f About TinyTask 1.70", self.show_about)
        ]
        
        for text, command in options:
            tk.Button(menu_window, text=text, width=30, anchor=tk.W, command=command, bg="white",
                     relief=tk.FLAT, justify=tk.LEFT).pack(fill=tk.X, padx=5, pady=2)
    
    def show_speed_menu(self):
        """Show speed selection menu"""
        speed_window = tk.Toplevel(self.root)
        speed_window.title("Play Speed")
        speed_window.geometry("250x200")
        speed_window.transient(self.root)
        speed_window.grab_set()
        speed_window.configure(bg="#f0f0f0")
        
        speeds = [
            ("\u00bd", 0.5),
            ("1x (original)", 1.0),
            ("2x", 2.0),
            ("100x", 100.0),
            ("Custom...", None)
        ]
        
        for text, speed in speeds:
            if speed is not None:
                tk.Button(speed_window, text=f"Play Speed: {text}", command=lambda s=speed: self.set_speed(s),
                         width=25, bg="white").pack(pady=5)
            else:
                tk.Button(speed_window, text="Play Custom Speed: 8x", command=self.show_custom_speed,
                         width=25, bg="white").pack(pady=5)
    
    def set_speed(self, speed):
        """Set playback speed"""
        self.play_speed = speed
        messagebox.showinfo("Speed Set", f"Playback speed set to {speed}x")
    
    def show_custom_speed(self):
        """Show custom speed input"""
        speed_input = simpledialog.askfloat("Custom Speed", "Enter speed multiplier:")
        if speed_input:
            self.play_speed = speed_input
            messagebox.showinfo("Speed Set", f"Playback speed set to {speed_input}x")
    
    def show_repeat_menu(self):
        """Show repeat count menu"""
        repeat = simpledialog.askinteger("Repeat Count", "Enter number of repeats:", initialvalue=self.loop_count)
        if repeat:
            self.loop_count = repeat
            messagebox.showinfo("Repeat Set", f"Macro will repeat {repeat} times")
    
    def show_export_menu(self):
        """Show export options"""
        export_window = tk.Toplevel(self.root)
        export_window.title("Export")
        export_window.geometry("300x150")
        export_window.transient(self.root)
        export_window.grab_set()
        export_window.configure(bg="#f0f0f0")
        
        tk.Label(export_window, text="Export Format:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(pady=10)
        
        tk.Button(export_window, text="Export as .EXE", width=30, bg="white",
                 command=self.export_exe).pack(pady=5)
        tk.Button(export_window, text="Export as .REC", width=30, bg="white",
                 command=self.export_rec).pack(pady=5)
    
    def export_exe(self):
        """Export as executable"""
        messagebox.showinfo("Export EXE", "EXE export requires PyInstaller.\n\nPlease use 'Save' for .rec format instead.")
    
    def export_rec(self):
        """Export as .rec file"""
        if not self.current_macro_actions:
            messagebox.showwarning("No Macro", "Record or load a macro first!")
            return
        
        file_path = filedialog.asksaveasfilename(defaultextension=".rec", filetypes=[("REC files", "*.rec")])
        if file_path:
            try:
                self.manager.save_macro(file_path.replace('.rec', ''), self.current_macro_actions)
                messagebox.showinfo("Success", f"Macro exported to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {str(e)}")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """TinyTask Clone v1.0

A lightweight macro automation tool
that records and plays back keyboard
and mouse actions.

Features:
- Record mouse and keyboard actions
- Adjustable playback speed
- Loop/repeat functionality
- Save/load macros
- Always-on-top interface

Created in Python with tkinter"""
        messagebox.showinfo("About TinyTask", about_text)
    
    def toggle_window_size(self):
        """Toggle window size"""
        if self.root.winfo_width() > 400:
            self.root.geometry("400x150")
        else:
            self.root.geometry("600x200")


if __name__ == "__main__":
    root = tk.Tk()
    app = TinyTaskGUI(root)
    root.mainloop()
