import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
import threading
import speech_recognition as sr
import pyttsx3
import win32print
import win32api
import os
import time
from datetime import datetime

class SpeechToTextAssistant:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Speech-to-Text Paper Writing Assistant")
        self.root.state('zoomed')
        
        self._initialize_components()
        self.setup_variables()
        self.setup_gui()
        self.calibrate_microphone()
        
        self.listening = False
        self.listen_thread = None

    def _initialize_components(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.tts_engine = pyttsx3.init()
        self._setup_tts()

    def _setup_tts(self):
        voices = self.tts_engine.getProperty('voices')
        if voices:
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
        self.tts_engine.setProperty('rate', 150)
        self.tts_engine.setProperty('volume', 0.9)
        
    def setup_variables(self):
        self.current_page = 1
        self.word_count = 0
        self.word_limit = 250
        self.pages_content = {}
        self.current_text = ""
        self.waiting_for_response = False
        
    def setup_gui(self):
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Settings", menu=settings_menu)
        settings_menu.add_command(label="Set Word Limit", command=self.prompt_for_word_limit)

        info_frame = tk.Frame(main_frame, bg='#f0f0f0')
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.page_label = tk.Label(info_frame, text=f"Page: {self.current_page}", 
                                  font=('Arial', 14, 'bold'), bg='#f0f0f0')
        self.page_label.pack(side=tk.LEFT)
        
        self.word_count_label = tk.Label(info_frame, text=f"Words: {self.word_count}/{self.word_limit}", 
                                        font=('Arial', 14, 'bold'), bg='#f0f0f0')
        self.word_count_label.pack(side=tk.RIGHT)
        
        self.text_area = scrolledtext.ScrolledText(main_frame, font=('Arial', 12), 
                                                  wrap=tk.WORD, state=tk.NORMAL)
        self.text_area.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill=tk.X)
        
        self.start_button = tk.Button(button_frame, text="Start Listening", 
                                     command=self.start_listening, font=('Arial', 12, 'bold'),
                                     bg='#4CAF50', fg='white', padx=20, pady=10)
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.pause_button = tk.Button(button_frame, text="Pause Listening", 
                                     command=self.pause_listening, font=('Arial', 12, 'bold'),
                                     bg='#FF9800', fg='white', padx=20, pady=10, state=tk.DISABLED)
        self.pause_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.end_button = tk.Button(button_frame, text="End Program", 
                                   command=self.end_program, font=('Arial', 12, 'bold'),
                                   bg='#f44336', fg='white', padx=20, pady=10)
        self.end_button.pack(side=tk.LEFT)
        
        status_frame = tk.Frame(main_frame, bg='#f0f0f0')
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = tk.Label(status_frame, text="Ready to start", 
                                    font=('Arial', 10), bg='#f0f0f0', fg='#666666')
        self.status_label.pack()
        
    def prompt_for_word_limit(self):
        new_limit = simpledialog.askinteger("Set Word Limit", "Enter new word limit per page:",
                                            parent=self.root,
                                            minvalue=1,
                                            initialvalue=self.word_limit)
        if new_limit is not None:
            self.word_limit = new_limit
            self.update_display()
            messagebox.showinfo("Success", f"Word limit updated to {self.word_limit}.")

    def calibrate_microphone(self):
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except Exception as e:
            messagebox.showerror("Error", f"Microphone calibration failed: {str(e)}")
            
    def speak(self, text):
        def speak_thread():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")
        
        thread = threading.Thread(target=speak_thread, daemon=True)
        thread.start()
        
    def update_display(self):
        self.root.after(0, self._update_display_safe)
        
    def _update_display_safe(self):
        try:
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(1.0, self.current_text)
            self.text_area.see(tk.END)
            
            self.word_count_label.config(text=f"Words: {self.word_count}/{self.word_limit}")
            self.page_label.config(text=f"Page: {self.current_page}")
        except Exception as e:
            print(f"Display update error: {e}")
            
    def count_words(self, text):
        return len(text.split()) if text.strip() else 0
        
    def process_speech(self, text):
        text = text.strip()
        if not text:
            return

        if self._handle_voice_commands(text):
            return

        self._append_text(text)
        self._check_word_limit()

    def _handle_voice_commands(self, text):
        text_lower = text.lower()

        if self.waiting_for_response:
            if "save" in text_lower:
                self.save_current_page()
                self.waiting_for_response = False
                return True
            elif "continue" in text_lower:
                self.waiting_for_response = False
                self.root.after(0, lambda: self.status_label.config(text="Listening..."))
                return True

        if "end this program" in text_lower:
            self.end_program()
            return True

        return False

    def _append_text(self, text):
        if self.current_text and not self.current_text.endswith(' '):
            self.current_text += ' '
        self.current_text += text
        
        self.word_count = self.count_words(self.current_text)
        self.update_display()

    def _check_word_limit(self):
        if self.word_count >= self.word_limit and not self.waiting_for_response:
            self.waiting_for_response = True
            self.root.after(0, lambda: self.status_label.config(text="Word limit reached - waiting for response"))
            self.speak("Word limit reached. Continue or save?")
            
    def save_current_page(self):
        if self.current_text.strip():
            self.pages_content[self.current_page] = self.current_text.strip()
        
        self.current_page += 1
        self.current_text = ""
        self.word_count = 0
        
        self.update_display()
        self.root.after(0, lambda: self.status_label.config(text="Page saved - listening..."))
        
    def listen_continuously(self):
        while self.listening:
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                
                try:
                    text = self.recognizer.recognize_google(audio)
                    if text:
                        self.process_speech(text)
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    self.root.after(0, lambda: self.status_label.config(text=f"Recognition error: {e}"))
                    time.sleep(1)
                    
            except sr.WaitTimeoutError:
                pass
            except Exception as e:
                self.root.after(0, lambda: self.status_label.config(text=f"Listening error: {e}"))
                time.sleep(1)
                
    def start_listening(self):
        if not self.listening:
            self.listening = True
            self.listen_thread = threading.Thread(target=self.listen_continuously, daemon=True)
            self.listen_thread.start()
            
            self.start_button.config(state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)
            self.status_label.config(text="Listening...")
            
    def pause_listening(self):
        self.listening = False
        self.waiting_for_response = False
        
        self.start_button.config(state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED)
        self.status_label.config(text="Paused")
        
    def save_all_pages(self):
        if self.current_text.strip():
            self.pages_content[self.current_page] = self.current_text.strip()
            
        if not self.pages_content:
            return None
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"speech_to_text_document_{timestamp}.txt"
        
        total_pages = len(self.pages_content)
        total_words = sum(self.count_words(content) for content in self.pages_content.values())
        save_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            with open(filename, 'w', encoding='utf-8') as file:
                # Write header
                file.write("="*50 + "\n")
                file.write("Speech-to-Text Document\n")
                file.write("="*50 + "\n")
                file.write(f"Date Saved: {save_time}\n")
                file.write(f"Total Pages: {total_pages}\n")
                file.write(f"Total Words: {total_words}\n")
                file.write("="*50 + "\n\n")

                # Write page content
                for page_num in sorted(self.pages_content.keys()):
                    page_content = self.pages_content[page_num]
                    page_word_count = self.count_words(page_content)
                    file.write(f"--- Page {page_num} (Words: {page_word_count}) ---\n\n")
                    file.write(page_content)
                    file.write(f"\n\n--- End of Page {page_num} ---\n\n")
                    
            return filename
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file: {str(e)}")
            return None
            
    def print_file(self, filename):
        if not filename or not os.path.exists(filename):
            return False
            
        try:
            win32api.ShellExecute(0, "print", filename, None, ".", 0)
            return True
        except Exception as e:
            try:
                printer_name = win32print.GetDefaultPrinter()
                win32api.ShellExecute(0, "printto", filename, f'"{printer_name}"', ".", 0)
                return True
            except Exception as e2:
                messagebox.showerror("Print Error", f"Failed to print: {str(e2)}")
                return False
                
    def end_program(self):
        self.listening = False
        
        if self.pages_content or self.current_text.strip():
            filename = self.save_all_pages()
            if filename:
                result = messagebox.askyesno("Print Document", 
                                           f"Document saved as {filename}. Do you want to print it?")
                if result:
                    if self.print_file(filename):
                        messagebox.showinfo("Success", "Document sent to printer successfully!")
                    else:
                        messagebox.showwarning("Print Failed", "Could not print the document.")
        
        self.root.quit()
        self.root.destroy()
        
    def run(self):
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.end_program)
            self.root.mainloop()
        except Exception as e:
            messagebox.showerror("Error", f"Application error: {str(e)}")

if __name__ == "__main__":
    try:
        app = SpeechToTextAssistant()
        app.run()
    except Exception as e:
        print(f"Failed to start application: {e}")
        input("Press Enter to exit...")
