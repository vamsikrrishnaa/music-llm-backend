from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import pipeline
import requests
import os

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from Vercel

# Use a small local model (no API, no auth required)
# TinyLLaMA or Phi-1.5 - small and free
try:
    generator = pipeline('text-generation', model='microsoft/phi-1_5', trust_remote_code=True)
except:
    # Fallback to a simple template if model fails
    generator = None

@app.route('/generate-description', methods=['POST'])
def generate_description():
    data = request.json
    track_title = data.get('track_title', 'Unknown Track')
    print(f"Generating description for: {track_title}")
    
    if generator:
        prompt = f"Write a short creative description for the song titled '{track_title}':"
        try:
            result = generator(prompt, max_length=60, num_return_sequences=1, truncation=True, do_sample=True, temperature=0.8)
            generated = result[0]['generated_text']
            print(f"Generated: {generated}")
            description = generated.replace(prompt, '').strip()
            if not description or len(description) < 10:
                description = f"A captivating track called '{track_title}' with an engaging melody."
        except Exception as e:
            print(f"Error: {e}")
            description = f"An amazing song titled '{track_title}'."
    else:
        # Fallback
        descriptions = [
            f"A mesmerizing melody in '{track_title}' that evokes emotions.",
            f"An upbeat tune '{track_title}' perfect for dancing.",
            f"A heartfelt composition '{track_title}' with soulful lyrics.",
            f"A dynamic masterpiece '{track_title}' full of energy."
        ]
        import random
        description = random.choice(descriptions)
    
    print(f"Final description: {description}")
    return jsonify({'description': description})

@app.route('/suggest-genre', methods=['POST'])
def suggest_genre():
    data = request.json
    title = data.get('title', '')
    artist = data.get('artist', '')
    
    if generator:
        prompt = f"Suggest 1-2 music genres for the song '{title}' by {artist}:"
        try:
            result = generator(prompt, max_length=30, num_return_sequences=1, truncation=True)
            suggestion = result[0]['generated_text'].replace(prompt, '').strip()
            # Extract genres (simple split by comma)
            genres = [g.strip() for g in suggestion.split(',') if g.strip()]
            if not genres:
                genres = ['Pop', 'Electronic']
        except:
            genres = ['Rock', 'Jazz']
    else:
        # Fallback genres
        fallback_genres = ['Pop', 'Rock', 'Electronic', 'Jazz', 'Hip-Hop', 'Classical']
        import random
        genres = random.sample(fallback_genres, 2)
    
    return jsonify({'genres': genres})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
