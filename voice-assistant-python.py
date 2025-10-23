import speech_recognition as sr
import pyttsx3
from datetime import datetime
import threading
import json
import os

class VoiceAssistant:
    def __init__(self):
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize text-to-speech
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)  # Speed of speech
        self.engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)
        
        # Storage for notes and reminders
        self.notes = []
        self.reminders = []
        self.running = True
        
        # Load saved data
        self.load_data()
        
    def speak(self, text):
        """Convert text to speech"""
        print(f"Assistant: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
    
    def listen(self):
        """Listen for voice input"""
        with self.microphone as source:
            print("\nListening...")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print("Processing...")
                text = self.recognizer.recognize_google(audio)
                print(f"You said: {text}")
                return text.lower()
            except sr.WaitTimeoutError:
                return ""
            except sr.UnknownValueError:
                self.speak("Sorry, I didn't understand that.")
                return ""
            except sr.RequestError:
                self.speak("Sorry, speech service is unavailable.")
                return ""
    
    def get_time(self):
        """Get current time"""
        now = datetime.now()
        time_str = now.strftime("%I:%M %p")
        return f"The time is {time_str}"
    
    def get_date(self):
        """Get current date"""
        now = datetime.now()
        date_str = now.strftime("%A, %B %d, %Y")
        return f"Today is {date_str}"
    
    def get_weather(self):
        """Get weather information (placeholder)"""
        return "Weather feature requires API integration. Currently showing sample: It is 72 degrees and partly cloudy."
    
    def add_note(self, note_text):
        """Add a note"""
        if note_text:
            note = {
                'text': note_text,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.notes.append(note)
            self.save_data()
            return f"Note added: {note_text}"
        return "Please tell me what to note"
    
    def read_notes(self):
        """Read all notes"""
        if not self.notes:
            return "You have no notes"
        
        response = f"You have {len(self.notes)} note"
        response += "s" if len(self.notes) > 1 else ""
        response += ". "
        
        for i, note in enumerate(self.notes, 1):
            response += f"Note {i}: {note['text']}. "
        
        return response
    
    def add_reminder(self, reminder_text):
        """Add a reminder"""
        if reminder_text:
            reminder = {
                'text': reminder_text,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.reminders.append(reminder)
            self.save_data()
            return f"Reminder set: {reminder_text}"
        return "Please tell me what to remind you about"
    
    def read_reminders(self):
        """Read all reminders"""
        if not self.reminders:
            return "You have no reminders"
        
        response = f"You have {len(self.reminders)} reminder"
        response += "s" if len(self.reminders) > 1 else ""
        response += ". "
        
        for i, reminder in enumerate(self.reminders, 1):
            response += f"Reminder {i}: {reminder['text']}. "
        
        return response
    
    def clear_notes(self):
        """Clear all notes"""
        self.notes = []
        self.save_data()
        return "All notes cleared"
    
    def clear_reminders(self):
        """Clear all reminders"""
        self.reminders = []
        self.save_data()
        return "All reminders cleared"
    
    def get_help(self):
        """Provide help information"""
        return """I can help you with the following commands:
        Say 'time' to get the current time.
        Say 'date' to get today's date.
        Say 'weather' to get weather information.
        Say 'add note' followed by your note.
        Say 'read notes' to hear all your notes.
        Say 'remind me' followed by what you want to remember.
        Say 'read reminders' to hear all reminders.
        Say 'clear notes' or 'clear reminders' to delete them.
        Say 'exit' or 'quit' to stop the assistant.
        Say 'help' anytime to hear this message again."""
    
    def save_data(self):
        """Save notes and reminders to file"""
        data = {
            'notes': self.notes,
            'reminders': self.reminders
        }
        try:
            with open('assistant_data.json', 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def load_data(self):
        """Load notes and reminders from file"""
        try:
            if os.path.exists('assistant_data.json'):
                with open('assistant_data.json', 'r') as f:
                    data = json.load(f)
                    self.notes = data.get('notes', [])
                    self.reminders = data.get('reminders', [])
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def process_command(self, command):
        """Process voice commands"""
        response = ""
        
        if 'time' in command:
            response = self.get_time()
        
        elif 'date' in command:
            response = self.get_date()
        
        elif 'weather' in command:
            response = self.get_weather()
        
        elif 'add note' in command or 'create note' in command:
            note_text = command.replace('add note', '').replace('create note', '').strip()
            response = self.add_note(note_text)
        
        elif 'read notes' in command or 'show notes' in command:
            response = self.read_notes()
        
        elif 'remind me' in command or 'add reminder' in command:
            reminder_text = command.replace('remind me', '').replace('add reminder', '').strip()
            response = self.add_reminder(reminder_text)
        
        elif 'read reminders' in command or 'show reminders' in command:
            response = self.read_reminders()
        
        elif 'clear notes' in command:
            response = self.clear_notes()
        
        elif 'clear reminders' in command:
            response = self.clear_reminders()
        
        elif 'help' in command or 'what can you do' in command:
            response = self.get_help()
        
        elif 'exit' in command or 'quit' in command or 'stop' in command:
            response = "Goodbye! Have a great day!"
            self.running = False
        
        else:
            response = "I didn't understand that command. Say 'help' to hear what I can do."
        
        return response
    
    def run(self):
        """Main loop for the assistant"""
        self.speak("Voice assistant started. Say 'help' to learn what I can do.")
        
        while self.running:
            command = self.listen()
            
            if command:
                response = self.process_command(command)
                self.speak(response)
        
        self.save_data()

def main():
    """Main function to start the assistant"""
    print("=" * 60)
    print("Voice Assistant for Visually Impaired Users")
    print("=" * 60)
    print("\nInitializing...")
    
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except KeyboardInterrupt:
        print("\n\nAssistant stopped by user.")
    except Exception as e:
        print(f"\nError: {e}")
        print("Make sure you have installed required packages:")
        print("pip install SpeechRecognition pyttsx3 pyaudio")

if __name__ == "__main__":
    main()
