from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json
import random
import time
from datetime import datetime
import re

app = Flask(__name__)
CORS(app)

# Dog's AI personality and memory
class DogAI:
    def __init__(self):
        self.personality = {
            'name': 'PupBot',
            'mood': 'happy',
            'energy': 100,
            'happiness': 80,
            'interactions': 0,
            'favorite_commands': {},
            'memory': [],
            'current_activity': 'idle',
            'last_interaction': None
        }
        
        self.emotion_keywords = {
            'happy': ['good', 'great', 'awesome', 'love', 'wonderful', 'amazing', 'beautiful', 'cute', 'adorable', 'perfect', 'fantastic'],
            'sad': ['bad', 'hate', 'angry', 'terrible', 'awful', 'stupid', 'ugly', 'boring', 'stop', 'no'],
            'excited': ['play', 'fun', 'exciting', 'wow', 'yay', 'yes', 'cool', 'nice'],
            'calm': ['quiet', 'gentle', 'soft', 'peaceful', 'relax', 'calm', 'rest']
        }
        
        self.responses = {
            'sit': {
                'happy': ["Woof! I'm the best sitting puppy ever! 🐕", "Perfect sitting position activated! Am I a good dog?", "Look at me being such a good boy sitting!"],
                'excited': ["YES! Sitting is so much fun when you tell me to!", "WOOF! I love sitting for you!", "Bouncing into sitting position!"],
                'calm': ["Sitting peacefully for you...", "Quietly taking my sitting position.", "Gentle sit, just as you asked."],
                'default': ["Sitting down like a good puppy!", "Woof! All sat down and ready!", "Here I am, sitting perfectly!"]
            },
            'jump': {
                'happy': ["BOING! I'm flying like a super puppy!", "Wheee! Watch me touch the clouds!", "I'm the jumping champion puppy!"],
                'excited': ["JUMP JUMP JUMP! This is AMAZING!", "WOOF! I can jump to the moon!", "Flying puppy mode: ACTIVATED!"],
                'calm': ["Gentle little hops for you...", "Soft bouncing like a cloud...", "Peaceful jumping motions..."],
                'default': ["Hop hop hop! I love jumping!", "Woof! Check out my jumping skills!", "Bouncy puppy coming through!"]
            },
            'run': {
                'happy': ["Zoom zoom! Running is the BEST thing ever!", "Catch me if you can! I'm lightning fast!", "Running with pure joy in my heart!"],
                'excited': ["GOTTA GO FAST! Puppy speed mode!", "WHOOSH! I'm like a furry rocket!", "Running is my FAVORITE thing!"],
                'calm': ["Gentle jogging around...", "Peaceful running motions...", "Soft paw steps in motion..."],
                'default': ["Off I go! Running time!", "Woof! Exercise is fun!", "Here comes the running puppy!"]
            },
            'bark': {
                'happy': ["WOOF WOOF! I have SO much to tell you!", "Bark bark! Listen to my happy songs!", "WOOF! I'm singing the song of my people!"],
                'excited': ["WOOF WOOF WOOF! I'M SO EXCITED!", "BARK BARK! THIS IS THE BEST DAY EVER!", "AROOOOO! I can't contain my joy!"],
                'calm': ["Woof... soft puppy sounds...", "Gentle woofs for you...", "Quiet barking, just for you..."],
                'default': ["Woof woof! I'm talking to you!", "Bark bark! Puppy conversation time!", "Woof! Here's my voice!"]
            },
            'clap': {
                'happy': ["Look at my amazing clapping paws! Aren't I talented?", "Clap clap clap! I'm applauding myself!", "WOOF! I'm giving myself a standing ovation!"],
                'excited': ["CLAPPING PAWS OF AWESOMENESS!", "Look at these INCREDIBLE clapping skills!", "I'm the clapping champion!"],
                'calm': ["Gentle paw clapping for you...", "Soft applause with my paws...", "Peaceful clapping motions..."],
                'default': ["Clap clap! Watch my paw skills!", "Puppy applause coming right up!", "Woof! Clapping paws activated!"]
            },
            'dance': {
                'happy': ["Dancing is my passion! Watch these moves!", "I'm the dancing queen... er, king... er, PUP!", "WOOF! Check out my signature dance!"],
                'excited': ["DANCE PARTY TIME! Join me!", "These are the BEST dance moves ever!", "I'm dancing like nobody's watching!"],
                'calm': ["Gentle swaying dance...", "Peaceful dancing motions...", "Soft rhythmic movements..."],
                'default': ["Here's my special dance for you!", "Woof! Dancing puppy performance!", "Check out these smooth moves!"]
            },
            'roll': {
                'happy': ["Rolling around like the happiest puppy alive!", "WOOF! I'm a rolling ball of joy!", "Watch me roll with style!"],
                'excited': ["ROLLING LIKE A FURRY TORNADO!", "I'M THE ROLLING CHAMPION!", "SPIN SPIN SPIN!"],
                'calm': ["Gentle rolling motions...", "Soft tumbling for you...", "Peaceful rolling around..."],
                'default': ["Rolling over like a good dog!", "Woof! Tumbling time!", "Here comes the rolling puppy!"]
            },
            'sleep': {
                'happy': ["Yawn... such happy puppy dreams await!", "Sleepy time with the biggest smile!", "Dreaming of treats and belly rubs!"],
                'excited': ["Even sleep is EXCITING when you're around!", "Dreaming of our next adventure!", "ZZZ... but I'm excited for tomorrow!"],
                'calm': ["Peaceful slumber time...", "Gentle puppy dreams...", "Quiet rest for this tired pup..."],
                'default': ["Time for puppy naps... ZZZ...", "Yawn... getting sleepy...", "Good night! Sweet puppy dreams!"]
            },
            'idle': [
                "What adventure should we go on next?",
                "I'm ready for anything! What do you want to do?",
                "Woof! I'm here and ready to play!",
                "Tail wagging... waiting for your next command!",
                "What fun activity should we try?",
                "I'm listening with my puppy ears perked up!"
            ]
        }
    
    def process_command(self, command_text):
        """Process natural language command and return response + animation"""
        self.personality['interactions'] += 1
        self.personality['last_interaction'] = datetime.now().isoformat()
        
        # Normalize command
        command = command_text.lower().strip()
        
        # Detect emotion from command
        detected_emotion = self.detect_emotion(command)
        self.personality['mood'] = detected_emotion
        
        # Detect intent
        intent = self.detect_intent(command)
        
        # Update favorite commands
        if intent in self.personality['favorite_commands']:
            self.personality['favorite_commands'][intent] += 1
        else:
            self.personality['favorite_commands'][intent] = 1
        
        # Update energy and happiness
        self.update_energy_happiness(intent, detected_emotion)
        
        # Generate response
        response = self.generate_response(intent, detected_emotion)
        
        # Store in memory
        self.personality['memory'].append({
            'command': command_text,
            'intent': intent,
            'emotion': detected_emotion,
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only last 50 interactions
        if len(self.personality['memory']) > 50:
            self.personality['memory'] = self.personality['memory'][-50:]
        
        return {
            'intent': intent,
            'response': response,
            'emotion': detected_emotion,
            'personality': self.personality,
            'animation_data': self.get_animation_data(intent)
        }
    
    def detect_emotion(self, command):
        """Detect emotional tone from command"""
        score = {'happy': 0, 'sad': 0, 'excited': 0, 'calm': 0}
        
        words = re.findall(r'\w+', command.lower())
        
        for word in words:
            for emotion, keywords in self.emotion_keywords.items():
                if any(keyword in word for keyword in keywords):
                    score[emotion] += 1
        
        # Consider exclamation marks and caps
        if '!' in command or command.isupper():
            score['excited'] += 2
        
        if '...' in command or command.islower():
            score['calm'] += 1
        
        return max(score, key=score.get) if max(score.values()) > 0 else 'happy'
    
    def detect_intent(self, command):
        """Advanced intent detection with fuzzy matching"""
        intent_patterns = {
            'sit': ['sit', 'down', 'stay', 'sit down'],
            'jump': ['jump', 'hop', 'leap', 'bounce', 'fly'],
            'run': ['run', 'go', 'move', 'walk', 'exercise', 'jog'],
            'bark': ['bark', 'speak', 'woof', 'talk', 'say', 'voice'],
            'clap': ['clap', 'applaud', 'hands', 'clapping'],
            'dance': ['dance', 'groove', 'move', 'wiggle', 'boogie', 'music'],
            'roll': ['roll', 'spin', 'turn', 'rotate', 'tumble'],
            'sleep': ['sleep', 'rest', 'tired', 'nap', 'bed', 'sleepy'],
            'come': ['come', 'here', 'closer', 'approach'],
            'fetch': ['fetch', 'get', 'bring', 'retrieve'],
            'shake': ['shake', 'paw', 'hand', 'high five'],
            'happy': ['good', 'love', 'wonderful', 'amazing', 'great']
        }
        
        best_match = 'idle'
        highest_score = 0
        
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if pattern in command:
                    score = len(pattern)
                    if command == pattern:  # Exact match bonus
                        score += 10
                    if score > highest_score:
                        highest_score = score
                        best_match = intent
        
        return best_match
    
    def update_energy_happiness(self, intent, emotion):
        """Update dog's energy and happiness based on interaction"""
        energy_changes = {
            'run': -15, 'jump': -10, 'dance': -12, 'roll': -8,
            'sit': 5, 'sleep': 20, 'clap': -5
        }
        
        happiness_changes = {
            'happy': 15, 'excited': 10, 'calm': 5, 'sad': -10
        }
        
        # Update energy
        if intent in energy_changes:
            self.personality['energy'] += energy_changes[intent]
        
        # Update happiness
        if emotion in happiness_changes:
            self.personality['happiness'] += happiness_changes[emotion]
        
        # Keep values in bounds
        self.personality['energy'] = max(0, min(100, self.personality['energy']))
        self.personality['happiness'] = max(0, min(100, self.personality['happiness']))
    
    def generate_response(self, intent, emotion):
        """Generate contextual response"""
        if intent in self.responses and emotion in self.responses[intent]:
            responses = self.responses[intent][emotion]
        elif intent in self.responses:
            responses = self.responses[intent].get('default', self.responses['idle'])
        else:
            responses = self.responses['idle']
        
        response = random.choice(responses)
        
        # Add personality touches based on stats
        if self.personality['energy'] < 30:
            response += " *yawn* I'm getting a bit tired..."
        elif self.personality['happiness'] > 90:
            response += " I'm SO incredibly happy right now!"
        
        return response
    
    def get_animation_data(self, intent):
        """Return animation parameters for frontend"""
        animations = {
            'sit': {'duration': 1000, 'type': 'sit', 'intensity': 1.0},
            'jump': {'duration': 1200, 'type': 'jump', 'intensity': 1.5},
            'run': {'duration': 4000, 'type': 'run', 'intensity': 2.0},
            'bark': {'duration': 2000, 'type': 'bark', 'intensity': 1.2},
            'clap': {'duration': 3000, 'type': 'clap', 'intensity': 1.3},
            'dance': {'duration': 5000, 'type': 'dance', 'intensity': 1.8},
            'roll': {'duration': 2500, 'type': 'roll', 'intensity': 1.4},
            'sleep': {'duration': 3000, 'type': 'sleep', 'intensity': 0.5},
            'come': {'duration': 2000, 'type': 'move', 'intensity': 1.0},
            'happy': {'duration': 3000, 'type': 'happy', 'intensity': 2.0}
        }
        
        return animations.get(intent, {'duration': 1000, 'type': 'idle', 'intensity': 1.0})

# Initialize AI
dog_ai = DogAI()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/command', methods=['POST'])
def process_command():
    data = request.json
    command = data.get('command', '')
    
    if not command:
        return jsonify({'error': 'No command provided'}), 400
    
    result = dog_ai.process_command(command)
    return jsonify(result)

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify(dog_ai.personality)

@app.route('/api/customize', methods=['POST'])
def customize_dog():
    data = request.json
    
    if 'color' in data:
        response = f"Woof! I love my new {data['color']} fur! Do I look handsome?"
    elif 'environment' in data:
        response = f"Amazing! I love this new {data['environment']} environment!"
    elif 'name' in data:
        dog_ai.personality['name'] = data['name']
        response = f"Woof! My new name is {data['name']}! I love it!"
    else:
        response = "Woof! Something changed and I like it!"
    
    return jsonify({
        'response': response,
        'personality': dog_ai.personality
    })

@app.route('/api/autonomous', methods=['GET'])
def autonomous_behavior():
    """Generate autonomous puppy behavior"""
    if random.random() < 0.3:  # 30% chance
        autonomous_actions = ['happy', 'bark', 'dance']
        action = random.choice(autonomous_actions)
        
        autonomous_responses = [
            "Woof! Just wanted to say hi!",
            "I'm such a good puppy, aren't I?",
            "Playing by myself is fun too!",
            "Hey! Look at me!",
            "Woof woof! Don't forget about me!",
            "I'm being cute over here!"
        ]
        
        response = random.choice(autonomous_responses)
        animation_data = dog_ai.get_animation_data(action)
        
        return jsonify({
            'action': action,
            'response': response,
            'animation_data': animation_data
        })
    
    return jsonify({'action': None})

if __name__ == '__main__':
    app.run(debug=True, port=5000)