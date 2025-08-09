import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext, colorchooser
import threading
import datetime
import os
import random
import json
import pickle
import webbrowser
import subprocess
import platform
from tkinter import font as tkfont

from phase3 import get_python_dsa_response, QUIZ_QUESTIONS, FUN_FACTS, TIPS, award_xp, get_level, USER_XP, OPENAI_AVAILABLE

class ChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Pybot - Python + DSA Assistant (Advanced)")
        self.root.geometry("1000x750")
        self.theme = "light"
        self.quiz_active = False
        self.quiz_answer = None
        self.ai_context = []
        self.history = []
        self.chat_history = []
        self.search_results = []
        self.current_search_index = 0
        self.auto_complete_active = False
        self.voice_enabled = False
        self.stats = {
            "messages_sent": 0,
            "quizzes_taken": 0,
            "quizzes_correct": 0,
            "sessions": 0,
            "total_time": 0,
            "start_time": datetime.datetime.now()
        }
        
        # Theme colors
        self.themes = {
            "light": {
                "bg": "#ffffff",
                "fg": "#000000",
                "chat_bg": "#f8f8f8",
                "button_bg": "#e0e0e0",
                "button_fg": "#000000",
                "entry_bg": "#ffffff",
                "entry_fg": "#000000",
                "highlight_bg": "#e3f2fd",
                "code_bg": "#f5f5f5"
            },
            "dark": {
                "bg": "#2d2d2d",
                "fg": "#ffffff",
                "chat_bg": "#3d3d3d",
                "button_bg": "#4d4d4d",
                "button_fg": "#ffffff",
                "entry_bg": "#3d3d3d",
                "entry_fg": "#ffffff",
                "highlight_bg": "#1e3a8a",
                "code_bg": "#2d2d2d"
            },
            "blue": {
                "bg": "#1e3a8a",
                "fg": "#ffffff",
                "chat_bg": "#3b82f6",
                "button_bg": "#1d4ed8",
                "button_fg": "#ffffff",
                "entry_bg": "#3b82f6",
                "entry_fg": "#ffffff",
                "highlight_bg": "#1e40af",
                "code_bg": "#1e3a8a"
            },
            "green": {
                "bg": "#064e3b",
                "fg": "#ffffff",
                "chat_bg": "#059669",
                "button_bg": "#047857",
                "button_fg": "#ffffff",
                "entry_bg": "#059669",
                "entry_fg": "#ffffff",
                "highlight_bg": "#065f46",
                "code_bg": "#064e3b"
            }
        }
        
        # Auto-complete suggestions
        self.suggestions = [
            "help", "quiz", "tip", "funfact", "resources", "xp",
            "stack", "queue", "recursion", "linked list", "binary tree",
            "sorting", "searching", "dynamic programming", "graph",
            "time complexity", "space complexity", "Big O notation"
        ]
        
        self.setup_ui()
        self.apply_theme()
        self.load_history()
        self.setup_keyboard_shortcuts()
        
        # Insert welcome message
        self.insert_bot("🎓 Welcome to Pybot - Python + DSA Assistant\nType 'help' to get started!")

    def setup_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Top toolbar
        self.create_toolbar(main_frame)
        
        # Status bar
        self.create_status_bar(main_frame)
        
        # Chat area with scrollbar
        chat_frame = tk.Frame(main_frame)
        chat_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # Chat display
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, 
            wrap=tk.WORD, 
            state='disabled', 
            font=("Consolas", 11),
            height=20
        )
        self.chat_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Right sidebar for quick actions
        self.create_sidebar(chat_frame)
        
        # Input area
        input_frame = tk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Input field and buttons
        self.entry = tk.Entry(input_frame, font=("Consolas", 12))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", self.send_message)
        self.entry.bind("<KeyRelease>", self.on_key_release)
        
        # Voice button
        self.voice_button = tk.Button(
            input_frame, 
            text="🎤", 
            command=self.toggle_voice,
            font=("Arial", 12)
        )
        self.voice_button.pack(side=tk.RIGHT, padx=(2, 0))
        
        # Send button
        self.send_button = tk.Button(
            input_frame, 
            text="Send", 
            command=self.send_message,
            font=("Arial", 10, "bold")
        )
        self.send_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        # Auto-complete listbox
        self.suggestion_listbox = tk.Listbox(input_frame, height=3)
        self.suggestion_listbox.pack_forget()

    def create_toolbar(self, parent):
        toolbar = tk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        # Theme selector
        theme_label = tk.Label(toolbar, text="Theme:")
        theme_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.theme_var = tk.StringVar(value=self.theme)
        theme_combo = ttk.Combobox(
            toolbar, 
            textvariable=self.theme_var,
            values=list(self.themes.keys()),
            state="readonly",
            width=10
        )
        theme_combo.pack(side=tk.LEFT, padx=(0, 10))
        theme_combo.bind("<<ComboboxSelected>>", self.change_theme)
        
        # Buttons
        buttons = [
            ("Save", self.save_chat, "💾"),
            ("Load", self.load_chat, "📂"),
            ("Clear", self.clear_chat, "🗑️"),
            ("Export", self.export_chat, "📤"),
            ("Search", self.show_search, "🔍"),
            ("History", self.show_history, "📜"),
            ("Stats", self.show_stats, "📊"),
            ("Settings", self.show_settings, "⚙️"),
            ("Help", self.show_help, "❓"),
            ("Code", self.show_code_runner, "💻"),
            ("Files", self.show_file_manager, "📁"),
            ("Web", self.open_web_resources, "🌐")
        ]
        
        for text, command, icon in buttons:
            btn = tk.Button(
                toolbar, 
                text=f"{icon} {text}", 
                command=command,
                font=("Arial", 9)
            )
            btn.pack(side=tk.LEFT, padx=2)

    def create_status_bar(self, parent):
        status_frame = tk.Frame(parent)
        status_frame.pack(fill=tk.X, pady=(0, 5))
        
        # XP display
        self.xp_label = tk.Label(status_frame, text="XP: 0 | Level: 1")
        self.xp_label.pack(side=tk.LEFT)
        
        # Session time
        self.time_label = tk.Label(status_frame, text="Session: 00:00:00")
        self.time_label.pack(side=tk.RIGHT)
        
        # Update timer
        self.update_timer()

    def create_sidebar(self, parent):
        sidebar = tk.Frame(parent, width=200)
        sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        
        # Quick actions
        actions_label = tk.Label(sidebar, text="Quick Actions", font=("Arial", 10, "bold"))
        actions_label.pack(pady=(0, 5))
        
        quick_buttons = [
            ("Start Quiz", self.start_quiz),
            ("Get Tip", self.get_tip),
            ("Fun Fact", self.get_fun_fact),
            ("Resources", self.show_resources),
            ("Code Runner", self.show_code_runner),
            ("File Manager", self.show_file_manager),
            ("Notifications", self.toggle_notifications),
            ("Screenshot", self.take_screenshot)
        ]
        
        for text, command in quick_buttons:
            btn = tk.Button(
                sidebar, 
                text=text, 
                command=command,
                font=("Arial", 9),
                width=15
            )
            btn.pack(pady=2)

    def setup_keyboard_shortcuts(self):
        self.root.bind("<Control-s>", lambda e: self.save_chat())
        self.root.bind("<Control-o>", lambda e: self.load_chat())
        self.root.bind("<Control-f>", lambda e: self.show_search())
        self.root.bind("<Control-h>", lambda e: self.show_history())
        self.root.bind("<Control-t>", lambda e: self.change_theme())
        self.root.bind("<Control-r>", lambda e: self.clear_chat())
        self.root.bind("<F1>", lambda e: self.show_help())
        self.root.bind("<Escape>", lambda e: self.hide_suggestions())
        self.root.bind("<Control-Shift-s>", lambda e: self.quick_save())
        self.root.bind("<Control-Shift-l>", lambda e: self.quick_load())
        self.root.bind("<Control-d>", lambda e: self.show_stats())
        self.root.bind("<Control-u>", lambda e: self.show_settings())
        self.root.bind("<Control-g>", lambda e: self.start_quiz())
        self.root.bind("<Control-v>", lambda e: self.toggle_voice())

    def on_key_release(self, event):
        if event.keysym in ['Up', 'Down', 'Left', 'Right']:
            return
        
        current_text = self.entry.get().lower()
        if len(current_text) >= 2:
            matching_suggestions = [s for s in self.suggestions if s.lower().startswith(current_text)]
            if matching_suggestions:
                self.show_suggestions(matching_suggestions)
            else:
                self.hide_suggestions()
        else:
            self.hide_suggestions()

    def show_suggestions(self, suggestions):
        self.suggestion_listbox.delete(0, tk.END)
        for suggestion in suggestions[:5]:  # Limit to 5 suggestions
            self.suggestion_listbox.insert(tk.END, suggestion)
        
        if not self.suggestion_listbox.winfo_ismapped():
            self.suggestion_listbox.pack(side=tk.TOP, fill=tk.X)
            self.suggestion_listbox.bind("<Double-Button-1>", self.select_suggestion)

    def hide_suggestions(self):
        self.suggestion_listbox.pack_forget()

    def select_suggestion(self, event):
        selection = self.suggestion_listbox.curselection()
        if selection:
            suggestion = self.suggestion_listbox.get(selection[0])
            self.entry.delete(0, tk.END)
            self.entry.insert(0, suggestion)
            self.hide_suggestions()

    def toggle_voice(self):
        self.voice_enabled = not self.voice_enabled
        if self.voice_enabled:
            self.voice_button.config(text="🔴")
            messagebox.showinfo("Voice", "Voice input enabled (simulated)")
        else:
            self.voice_button.config(text="🎤")
            messagebox.showinfo("Voice", "Voice input disabled")

    def update_timer(self):
      if isinstance(self.stats["start_time"], (int, float)):
        # Convert timestamp to datetime if stored as time.time()
        start_time = datetime.datetime.fromtimestamp(self.stats["start_time"])
      else:
        start_time = self.stats["start_time"]

      elapsed = datetime.datetime.now() - start_time
      hours, remainder = divmod(elapsed.seconds, 3600)
      minutes, seconds = divmod(remainder, 60)
      self.time_label.config(text=f"Session: {hours:02d}:{minutes:02d}:{seconds:02d}")
      self.root.after(1000, self.update_timer)


    # def update_timer(self):
    #     elapsed = datetime.datetime.now() - self.stats["start_time"]
    #     hours, remainder = divmod(elapsed.seconds, 3600)
    #     minutes, seconds = divmod(remainder, 60)
    #     self.time_label.config(text=f"Session: {hours:02d}:{minutes:02d}:{seconds:02d}")
    #     self.root.after(1000, self.update_timer)

    def change_theme(self, event=None):
        self.theme = self.theme_var.get()
        self.apply_theme()

    def apply_theme(self):
        colors = self.themes[self.theme]
        self.root.configure(bg=colors["bg"])
        
        # Configure chat display
        self.chat_display.configure(
            bg=colors["chat_bg"],
            fg=colors["fg"],
            insertbackground=colors["fg"]
        )
        
        # Configure entry
        self.entry.configure(
            bg=colors["entry_bg"],
            fg=colors["entry_fg"],
            insertbackground=colors["fg"]
        )
        
        # Configure buttons
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Button):
                        child.configure(
                            bg=colors["button_bg"],
                            fg=colors["button_fg"]
                        )

    def insert_user(self, msg):
        self.chat_display.config(state='normal')
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"\n[{timestamp}] 🧑 You: {msg}\n", "user")
        self.chat_display.see(tk.END)
        self.chat_display.config(state='disabled')
        
        # Add to history
        self.chat_history.append({
            "type": "user",
            "message": msg,
            "timestamp": datetime.datetime.now().isoformat()
        })
        
        # Update stats
        self.stats["messages_sent"] += 1

    def insert_bot(self, msg):
        self.chat_display.config(state='normal')
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"\n[{timestamp}] 🤖 Bot: {msg}\n", "bot")
        self.chat_display.see(tk.END)
        self.chat_display.config(state='disabled')
        
        # Add to history
        self.chat_history.append({
            "type": "bot",
            "message": msg,
            "timestamp": datetime.datetime.now().isoformat()
        })

    def send_message(self, event=None):
        user_input = self.entry.get().strip()
        if not user_input:
            return
        self.entry.delete(0, tk.END)
        self.hide_suggestions()
        self.insert_user(user_input)
        threading.Thread(target=self.process, args=(user_input,)).start()

    def quick_save(self):
        """Quick save without dialog"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"quick_save_{timestamp}.json"
            data = {
                "chat_history": self.chat_history,
                "history": self.history,
                "ai_context": self.ai_context,
                "stats": self.stats,
                "timestamp": datetime.datetime.now().isoformat()
            }
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            messagebox.showinfo("Quick Save", f"Chat saved as {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to quick save: {str(e)}")

    def quick_load(self):
        """Quick load the most recent save"""
        try:
            files = [f for f in os.listdir(".") if f.startswith("quick_save_") and f.endswith(".json")]
            if files:
                latest_file = max(files, key=os.path.getctime)
                with open(latest_file, 'r') as f:
                    data = json.load(f)
                
                self.chat_history = data.get("chat_history", [])
                self.history = data.get("history", [])
                self.ai_context = data.get("ai_context", [])
                self.stats.update(data.get("stats", {}))
                
                # Clear and reload chat display
                self.chat_display.config(state='normal')
                self.chat_display.delete(1.0, tk.END)
                self.chat_display.config(state='disabled')
                
                # Reload messages
                for msg in self.chat_history:
                    if msg["type"] == "user":
                        self.insert_user(msg["message"])
                    else:
                        self.insert_bot(msg["message"])
                
                self.update_xp_display()
                messagebox.showinfo("Quick Load", f"Loaded {latest_file}")
            else:
                messagebox.showinfo("Quick Load", "No quick save files found")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to quick load: {str(e)}")

    def process(self, user_input):
        if self.quiz_active:
            if user_input.lower() == self.quiz_answer.lower():
                xp, level = award_xp()
                self.stats["quizzes_taken"] += 1
                self.stats["quizzes_correct"] += 1
                self.insert_bot(f"✅ Correct! +50 XP\n🏅 Total XP: {xp} | Level: {level}")
                self.quiz_active = False
                self.update_xp_display()
                return
            elif user_input.lower() == "skip":
                self.stats["quizzes_taken"] += 1
                self.insert_bot(f"⏩ Skipped! Correct answer was: {self.quiz_answer}")
                self.quiz_active = False
                return
            else:
                self.insert_bot("❌ Try again or type 'skip'.")
                return

        # Handle additional commands
        if user_input.lower() == "quiz":
            q, a = random.choice(QUIZ_QUESTIONS)
            self.quiz_active = True
            self.quiz_answer = a
            self.insert_bot(f"🧠 Quiz: {q}\n(Answer or type 'skip')")
            return
        elif user_input.lower() == "clear":
            self.clear_chat()
            return
        elif user_input.lower() == "stats":
            self.show_stats()
            return
        elif user_input.lower() == "settings":
            self.show_settings()
            return
        elif user_input.lower() == "code":
            self.show_code_runner()
            return
        elif user_input.lower() == "files":
            self.show_file_manager()
            return
        elif user_input.lower() == "web":
            self.open_web_resources()
            return

        use_ai = OPENAI_AVAILABLE and os.environ.get("OPENAI_API_KEY")
        response = get_python_dsa_response(user_input, self.history, use_ai=use_ai, ai_context=self.ai_context)

        if use_ai and response and not response.startswith("[AI Error"):
            self.ai_context.append((user_input, response))
            self.ai_context = self.ai_context[-5:]

        self.history.append((user_input, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        self.insert_bot(response)

    def update_xp_display(self):
        level = get_level(USER_XP)
        self.xp_label.config(text=f"XP: {USER_XP} | Level: {level}")

    def start_quiz(self):
        q, a = random.choice(QUIZ_QUESTIONS)
        self.quiz_active = True
        self.quiz_answer = a
        self.insert_bot(f"🧠 Quiz: {q}\n(Answer or type 'skip')")

    def get_tip(self):
        tip = random.choice(TIPS)
        self.insert_bot(f"📌 Tip: {tip}")

    def get_fun_fact(self):
        fact = random.choice(FUN_FACTS)
        self.insert_bot(f"💡 Fun Fact: {fact}")

    def show_resources(self):
        resources_window = tk.Toplevel(self.root)
        resources_window.title("Learning Resources")
        resources_window.geometry("600x400")
        
        resources_text = scrolledtext.ScrolledText(resources_window, wrap=tk.WORD)
        resources_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        resources_text.insert(tk.END, "📚 Learning Resources:\n\n")
        resources_text.insert(tk.END, "🌐 Online Platforms:\n")
        resources_text.insert(tk.END, "• LeetCode: https://leetcode.com\n")
        resources_text.insert(tk.END, "• HackerRank: https://hackerrank.com\n")
        resources_text.insert(tk.END, "• GeeksforGeeks: https://geeksforgeeks.org\n\n")
        
        resources_text.insert(tk.END, "📖 Documentation:\n")
        resources_text.insert(tk.END, "• Python Docs: https://docs.python.org/3/\n")
        resources_text.insert(tk.END, "• Python Tutorial: https://docs.python.org/3/tutorial/\n\n")
        
        resources_text.insert(tk.END, "📚 Books:\n")
        resources_text.insert(tk.END, "• 'Python Crash Course' by Eric Matthes\n")
        resources_text.insert(tk.END, "• 'Introduction to Algorithms' by CLRS\n")
        resources_text.insert(tk.END, "• 'Cracking the Coding Interview' by Gayle McDowell\n")

    def show_code_runner(self):
        code_window = tk.Toplevel(self.root)
        code_window.title("Code Runner")
        code_window.geometry("700x500")
        
        # Code input
        code_label = tk.Label(code_window, text="Enter Python Code:")
        code_label.pack(pady=(10, 5))
        
        code_text = scrolledtext.ScrolledText(code_window, height=15, font=("Consolas", 10))
        code_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Run button
        run_button = tk.Button(code_window, text="Run Code", command=lambda: self.run_code(code_text.get(1.0, tk.END), output_text))
        run_button.pack(pady=(0, 10))
        
        # Output
        output_label = tk.Label(code_window, text="Output:")
        output_label.pack()
        
        output_text = scrolledtext.ScrolledText(code_window, height=8, font=("Consolas", 10))
        output_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def run_code(self, code, output_text):
        try:
            # Create a temporary file
            with open("temp_code.py", "w") as f:
                f.write(code)
            
            # Run the code
            result = subprocess.run(
                ["python", "temp_code.py"], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            
            output_text.delete(1.0, tk.END)
            if result.stdout:
                output_text.insert(tk.END, "Output:\n" + result.stdout)
            if result.stderr:
                output_text.insert(tk.END, "Errors:\n" + result.stderr)
            if result.returncode != 0:
                output_text.insert(tk.END, f"Exit code: {result.returncode}")
                
        except subprocess.TimeoutExpired:
            output_text.delete(1.0, tk.END)
            output_text.insert(tk.END, "Error: Code execution timed out")
        except Exception as e:
            output_text.delete(1.0, tk.END)
            output_text.insert(tk.END, f"Error: {str(e)}")
        finally:
            # Clean up
            if os.path.exists("temp_code.py"):
                os.remove("temp_code.py")

    def show_file_manager(self):
        file_window = tk.Toplevel(self.root)
        file_window.title("File Manager")
        file_window.geometry("600x400")
        
        # File operations frame
        file_frame = tk.Frame(file_window)
        file_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(file_frame, text="Upload File", command=self.upload_file).pack(side=tk.LEFT, padx=5)
        tk.Button(file_frame, text="Download Chat", command=self.export_chat).pack(side=tk.LEFT, padx=5)
        tk.Button(file_frame, text="Open Folder", command=self.open_folder).pack(side=tk.LEFT, padx=5)
        
        # File list
        file_list = tk.Listbox(file_window)
        file_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Populate with current directory files
        for file in os.listdir("."):
            if file.endswith((".py", ".json", ".txt")):
                file_list.insert(tk.END, file)

    def upload_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Python files", "*.py"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r') as f:
                    content = f.read()
                self.insert_bot(f"📁 File uploaded: {os.path.basename(filename)}\nContent preview:\n{content[:200]}...")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to read file: {str(e)}")

    def open_folder(self):
        if platform.system() == "Windows":
            os.startfile(".")
        elif platform.system() == "Darwin":  # macOS
            subprocess.run(["open", "."])
        else:  # Linux
            subprocess.run(["xdg-open", "."])

    def show_stats(self):
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistics Dashboard")
        stats_window.geometry("500x400")
        
        stats_text = scrolledtext.ScrolledText(stats_window, wrap=tk.WORD)
        stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Calculate statistics
        elapsed = datetime.datetime.now() - self.stats["start_time"]
        accuracy = (self.stats["quizzes_correct"] / max(self.stats["quizzes_taken"], 1)) * 100
        
        stats_text.insert(tk.END, "📊 Statistics Dashboard\n")
        stats_text.insert(tk.END, "=" * 30 + "\n\n")
        stats_text.insert(tk.END, f"⏱️ Session Time: {elapsed}\n")
        stats_text.insert(tk.END, f"💬 Messages Sent: {self.stats['messages_sent']}\n")
        stats_text.insert(tk.END, f"🧠 Quizzes Taken: {self.stats['quizzes_taken']}\n")
        stats_text.insert(tk.END, f"✅ Quizzes Correct: {self.stats['quizzes_correct']}\n")
        stats_text.insert(tk.END, f"📈 Accuracy: {accuracy:.1f}%\n")
        stats_text.insert(tk.END, f"🏅 Current XP: {USER_XP}\n")
        stats_text.insert(tk.END, f"📊 Current Level: {get_level(USER_XP)}\n")

    def show_settings(self):
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("400x300")
        
        # Settings frame
        settings_frame = tk.Frame(settings_window)
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Auto-save setting
        auto_save_var = tk.BooleanVar(value=True)
        tk.Checkbutton(settings_frame, text="Auto-save chat history", variable=auto_save_var).pack(anchor=tk.W)
        
        # Voice setting
        voice_var = tk.BooleanVar(value=self.voice_enabled)
        tk.Checkbutton(settings_frame, text="Enable voice input", variable=voice_var).pack(anchor=tk.W)
        
        # Font size
        tk.Label(settings_frame, text="Font Size:").pack(anchor=tk.W, pady=(10, 0))
        font_size = tk.Scale(settings_frame, from_=8, to=16, orient=tk.HORIZONTAL)
        font_size.set(11)
        font_size.pack(fill=tk.X)
        
        # Apply button
        tk.Button(settings_frame, text="Apply Settings", command=lambda: self.apply_settings(auto_save_var.get(), voice_var.get(), font_size.get())).pack(pady=10)

    def apply_settings(self, auto_save, voice, font_size):
        self.voice_enabled = voice
        if voice:
            self.voice_button.config(text="🔴")
        else:
            self.voice_button.config(text="🎤")
        
        # Update font size
        self.chat_display.config(font=("Consolas", font_size))
        self.entry.config(font=("Consolas", font_size))
        
        messagebox.showinfo("Settings", "Settings applied successfully!")

    def open_web_resources(self):
        """Open web resources in default browser"""
        resources = {
            "LeetCode": "https://leetcode.com",
            "HackerRank": "https://hackerrank.com",
            "GeeksforGeeks": "https://geeksforgeeks.org",
            "Python Docs": "https://docs.python.org/3/",
            "Stack Overflow": "https://stackoverflow.com",
            "GitHub": "https://github.com"
        }
        
        resource_window = tk.Toplevel(self.root)
        resource_window.title("Web Resources")
        resource_window.geometry("400x300")
        
        for name, url in resources.items():
            btn = tk.Button(
                resource_window, 
                text=f"🌐 {name}", 
                command=lambda u=url: webbrowser.open(u),
                font=("Arial", 10),
                width=20
            )
            btn.pack(pady=2)

    def show_help(self):
        help_window = tk.Toplevel(self.root)
        help_window.title("Help & Keyboard Shortcuts")
        help_window.geometry("600x500")
        
        help_text = scrolledtext.ScrolledText(help_window, wrap=tk.WORD)
        help_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        help_text.insert(tk.END, "❓ Help & Keyboard Shortcuts\n")
        help_text.insert(tk.END, "=" * 40 + "\n\n")
        
        help_text.insert(tk.END, "⌨️ Keyboard Shortcuts:\n")
        help_text.insert(tk.END, "• Ctrl+S: Save chat\n")
        help_text.insert(tk.END, "• Ctrl+O: Load chat\n")
        help_text.insert(tk.END, "• Ctrl+F: Search\n")
        help_text.insert(tk.END, "• Ctrl+H: Show history\n")
        help_text.insert(tk.END, "• Ctrl+R: Clear chat\n")
        help_text.insert(tk.END, "• F1: Show this help\n")
        help_text.insert(tk.END, "• Esc: Hide suggestions\n")
        help_text.insert(tk.END, "• Ctrl+Shift+S: Quick save\n")
        help_text.insert(tk.END, "• Ctrl+Shift+L: Quick load\n\n")
        
        help_text.insert(tk.END, "🤖 Bot Commands:\n")
        help_text.insert(tk.END, "• 'help': Show commands\n")
        help_text.insert(tk.END, "• 'quiz': Start a quiz\n")
        help_text.insert(tk.END, "• 'tip': Get a tip\n")
        help_text.insert(tk.END, "• 'funfact': Get a fun fact\n")
        help_text.insert(tk.END, "• 'resources': Show resources\n")
        help_text.insert(tk.END, "• 'xp': Show XP and level\n")
        help_text.insert(tk.END, "• 'clear': Clear chat\n")
        help_text.insert(tk.END, "• 'stats': Show statistics\n\n")
        
        help_text.insert(tk.END, "🎨 Features:\n")
        help_text.insert(tk.END, "• Multiple themes (Light, Dark, Blue, Green)\n")
        help_text.insert(tk.END, "• Auto-complete suggestions\n")
        help_text.insert(tk.END, "• Voice input (simulated)\n")
        help_text.insert(tk.END, "• Code runner with syntax highlighting\n")
        help_text.insert(tk.END, "• File manager and upload/download\n")
        help_text.insert(tk.END, "• Statistics dashboard\n")
        help_text.insert(tk.END, "• Search functionality\n")
        help_text.insert(tk.END, "• Web resource links\n")
        help_text.insert(tk.END, "• Session timer\n")
        help_text.insert(tk.END, "• XP and leveling system\n")
        help_text.insert(tk.END, "• Quiz system with scoring\n")

    def save_chat(self):
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            if filename:
                data = {
                    "chat_history": self.chat_history,
                    "history": self.history,
                    "ai_context": self.ai_context,
                    "stats": self.stats,
                    "timestamp": datetime.datetime.now().isoformat()
                }
                with open(filename, 'w') as f:
                    json.dump(data, f, indent=2)
                messagebox.showinfo("Success", f"Chat saved to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save chat: {str(e)}")

    def load_chat(self):
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            if filename:
                with open(filename, 'r') as f:
                    data = json.load(f)
                
                self.chat_history = data.get("chat_history", [])
                self.history = data.get("history", [])
                self.ai_context = data.get("ai_context", [])
                self.stats.update(data.get("stats", {}))
                
                # Clear and reload chat display
                self.chat_display.config(state='normal')
                self.chat_display.delete(1.0, tk.END)
                self.chat_display.config(state='disabled')
                
                # Reload messages
                for msg in self.chat_history:
                    if msg["type"] == "user":
                        self.insert_user(msg["message"])
                    else:
                        self.insert_bot(msg["message"])
                
                self.update_xp_display()
                messagebox.showinfo("Success", f"Chat loaded from {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load chat: {str(e)}")

    def clear_chat(self):
        if messagebox.askyesno("Confirm", "Are you sure you want to clear the chat?"):
            self.chat_display.config(state='normal')
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state='disabled')
            self.chat_history = []
            self.history = []
            self.ai_context = []
            self.insert_bot("🎓 Welcome to Pybot - Python + DSA Assistant\nType 'help' to get started!")

    def export_chat(self):
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("Pybot - Python + DSA ChatBot - Chat Export\n")
                    f.write("=" * 50 + "\n\n")
                    
                    for msg in self.chat_history:
                        timestamp = datetime.datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                        if msg["type"] == "user":
                            f.write(f"[{timestamp}] User: {msg['message']}\n")
                        else:
                            f.write(f"[{timestamp}] Bot: {msg['message']}\n")
                        f.write("\n")
                
                messagebox.showinfo("Success", f"Chat exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export chat: {str(e)}")

    def show_search(self):
        search_window = tk.Toplevel(self.root)
        search_window.title("Search Chat History")
        search_window.geometry("600x400")
        
        # Search frame
        search_frame = tk.Frame(search_window)
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        search_label = tk.Label(search_frame, text="Search:")
        search_label.pack(side=tk.LEFT)
        
        search_entry = tk.Entry(search_frame, width=40)
        search_entry.pack(side=tk.LEFT, padx=(5, 5))
        
        search_button = tk.Button(search_frame, text="Search", command=lambda: self.perform_search(search_entry.get(), results_text))
        search_button.pack(side=tk.LEFT)
        
        # Results
        results_text = scrolledtext.ScrolledText(search_window, wrap=tk.WORD, height=15)
        results_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def perform_search(self, query, results_text):
        if not query.strip():
            return
        
        results_text.delete(1.0, tk.END)
        results = []
        
        for msg in self.chat_history:
            if query.lower() in msg["message"].lower():
                results.append(msg)
        
        if results:
            results_text.insert(tk.END, f"Found {len(results)} results for '{query}':\n\n")
            for msg in results:
                timestamp = datetime.datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                if msg["type"] == "user":
                    results_text.insert(tk.END, f"[{timestamp}] User: {msg['message']}\n")
                else:
                    results_text.insert(tk.END, f"[{timestamp}] Bot: {msg['message']}\n")
                results_text.insert(tk.END, "\n")
        else:
            results_text.insert(tk.END, f"No results found for '{query}'")

    def show_history(self):
        history_window = tk.Toplevel(self.root)
        history_window.title("Chat History")
        history_window.geometry("700x500")
        
        # History display
        history_text = scrolledtext.ScrolledText(history_window, wrap=tk.WORD)
        history_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        if self.chat_history:
            history_text.insert(tk.END, f"Chat History ({len(self.chat_history)} messages):\n")
            history_text.insert(tk.END, "=" * 50 + "\n\n")
            
            for msg in self.chat_history:
                timestamp = datetime.datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                if msg["type"] == "user":
                    history_text.insert(tk.END, f"[{timestamp}] User: {msg['message']}\n")
                else:
                    history_text.insert(tk.END, f"[{timestamp}] Bot: {msg['message']}\n")
                history_text.insert(tk.END, "\n")
        else:
            history_text.insert(tk.END, "No chat history available.")

    def load_history(self):
        try:
            if os.path.exists("chat_history.json"):
                with open("chat_history.json", 'r') as f:
                    data = json.load(f)
                    self.chat_history = data.get("chat_history", [])
                    self.history = data.get("history", [])
                    self.stats.update(data.get("stats", {}))
        except Exception:
            pass

    def save_history(self):
        try:
            data = {
                "chat_history": self.chat_history,
                "history": self.history,
                "ai_context": self.ai_context,
                "stats": self.stats
            }
            with open("chat_history.json", 'w') as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def toggle_notifications(self):
        """Toggle notification system"""
        if not hasattr(self, 'notifications_enabled'):
            self.notifications_enabled = True
        
        self.notifications_enabled = not self.notifications_enabled
        status = "enabled" if self.notifications_enabled else "disabled"
        messagebox.showinfo("Notifications", f"Notifications {status}")
        
        if self.notifications_enabled:
            self.show_notification("Notifications enabled", "You'll now receive notifications for important events")

    def show_notification(self, title, message):
        """Show a notification"""
        if hasattr(self, 'notifications_enabled') and self.notifications_enabled:
            notification_window = tk.Toplevel(self.root)
            notification_window.title(title)
            notification_window.geometry("300x100")
            notification_window.attributes('-topmost', True)
            
            tk.Label(notification_window, text=message, font=("Arial", 10)).pack(pady=20)
            tk.Button(notification_window, text="OK", command=notification_window.destroy).pack()
            
            # Auto-close after 3 seconds
            notification_window.after(3000, notification_window.destroy)

    def take_screenshot(self):
        """Take a screenshot of the chat"""
        try:
            import pyautogui 
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            messagebox.showinfo("Screenshot", f"Screenshot saved as {filename}")
        except ImportError:
            messagebox.showerror("Error", "pyautogui not installed. Install with: pip install pyautogui")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to take screenshot: {str(e)}")

    def show_achievement(self, title, description):
        """Show an achievement notification"""
        achievement_window = tk.Toplevel(self.root)
        achievement_window.title("🏆 Achievement Unlocked!")
        achievement_window.geometry("400x200")
        achievement_window.configure(bg="#FFD700")
        
        tk.Label(
            achievement_window, 
            text="🏆", 
            font=("Arial", 48), 
            bg="#FFD700"
        ).pack(pady=(20, 0))
        
        tk.Label(
            achievement_window, 
            text=title, 
            font=("Arial", 14, "bold"), 
            bg="#FFD700"
        ).pack()
        
        tk.Label(
            achievement_window, 
            text=description, 
            font=("Arial", 10), 
            bg="#FFD700"
        ).pack(pady=10)
        
        tk.Button(
            achievement_window, 
            text="OK", 
            command=achievement_window.destroy
        ).pack()

    def on_closing(self):
        self.save_history()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatbotGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
