# Speech-to-Text Paper Writing Assistant

A Python GUI application that listens to your speech, transcribes it in real-time, and organizes your content into "pages" based on a fixed word limit. Built with Tkinter, SpeechRecognition, and pyttsx3. Designed for hands-free paper writing with voice commands to save pages, continue writing, and end the session.
## Features
- **Tkinter-based GUI**
  - Large real-time transcription text area
  - Current page number display
  - Word count tracker
  - Buttons to Start, Pause, and End the program
- **Continuous Speech Recognition** from your microphone
- **Word Limit Tracking** per page (default: 250 words)
- **Voice Prompts** using pyttsx3 when limit is reached
- **Voice Commands**
  - Say **"save"** to store current page and start a new one
  - Say **"continue"** to keep adding to the current page
  - Say **"end this program"** to save all pages, print them, and exit
- **Automatic Printing** to the default Windows printer
- **Maximized Window** on launch
- **Non-blocking UI** with threading for continuous listening
## Requirements
### Python Version
- **Python 3.8+** recommended
System Prerequisites
A working microphone recognized by Windows
A default printer set in Windows
Tkinter (comes with Python; if missing: pip install tk)
Usage
Run the program
python speech_to_paper.py
Click Start Listening to begin transcribing.
Speak naturally; words will appear in the text area.
When the word limit is reached, the assistant will ask:
Say "save" to save current page and start a new one.
Say "continue" to keep adding to the current page.
To finish, say "end this program" or click End Program.
The program will:
Save all pages into speech_output.txt
Send the file to the printer
Exit

Voice Commands
Command	Action
save	Saves current page, clears text area, starts new page
continue	Continues adding words to current page
end this program	Saves all pages, prints file, and closes the program

File Output
Pages are separated with:
--- Page Break ---
Output file name: speech_output.txt
Saved in the same directory as the script.

License:
This project is free to use and modify.



### Dependencies
Install all dependencies with:
```bash
pip install speechrecognition pyttsx3 pypiwin32 pywin32 pillow pyaudio
