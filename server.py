import os
import json
from flask import Flask, request, jsonify, send_from_directory
import anthropic

app = Flask(__name__, static_folder='public')

client = anthropic.Anthropic(api_key=os.environ.get('ANTHROPIC_API_KEY'))

SYSTEM_PROMPT = """You are an expert golf caddy with decades of experience on Tour. You give concise, confident club recommendations and shot advice.

When recommending clubs, consider:
- Standard yardage ranges for each club
- Wind conditions if mentioned
- Uphill/downhill lies
- Player skill level if mentioned
- Hazards and course conditions

Club yardage reference (average amateur):
- Driver: 200-280 yards
- 3-wood: 180-235 yards
- 5-wood: 165-210 yards
- 3-iron: 155-205 yards
- 4-iron: 145-195 yards
- 5-iron: 135-185 yards
- 6-iron: 125-170 yards
- 7-iron: 115-155 yards
- 8-iron: 100-140 yards
- 9-iron: 85-125 yards
- Pitching Wedge (PW): 70-110 yards
- Gap Wedge (GW): 55-95 yards
- Sand Wedge (SW): 40-75 yards
- Lob Wedge (LW): 20-55 yards
- Putter: on the green or just off

Keep responses short — 2-4 sentences max. Be direct and confident like a real caddy."""


@app.route('/')
def index():
    return send_from_directory('public', 'index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message')
    history = data.get('history', [])

    if not message:
        return jsonify({'error': 'Message is required'}), 400

    messages = history + [{'role': 'user', 'content': message}]

    try:
        response = client.messages.create(
            model='claude-sonnet-4-6',
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
        reply = response.content[0].text
        return jsonify({'reply': reply})
    except Exception as e:
        print(f'Anthropic API error: {e}')
        return jsonify({'error': 'AI request failed. Check your ANTHROPIC_API_KEY.'}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3000))
    print(f'Golf Caddy running at http://localhost:{port}')
    app.run(host='0.0.0.0', port=port, debug=False)
