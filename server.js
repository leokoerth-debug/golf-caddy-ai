const express = require('express');
const Anthropic = require('@anthropic-ai/sdk');
const path = require('path');

const app = express();
const PORT = 3000;

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

const client = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
});

const SYSTEM_PROMPT = `You are an expert golf caddy with decades of experience on Tour. You give concise, confident club recommendations and shot advice.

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

Keep responses short — 2-4 sentences max. Be direct and confident like a real caddy.`;

app.post('/api/chat', async (req, res) => {
  const { message, history } = req.body;

  if (!message) {
    return res.status(400).json({ error: 'Message is required' });
  }

  try {
    const messages = [
      ...(history || []),
      { role: 'user', content: message },
    ];

    const response = await client.messages.create({
      model: 'claude-sonnet-4-6',
      max_tokens: 300,
      system: SYSTEM_PROMPT,
      messages,
    });

    const reply = response.content[0].text;
    res.json({ reply });
  } catch (err) {
    console.error('Anthropic API error:', err.message);
    res.status(500).json({ error: 'AI request failed. Check your ANTHROPIC_API_KEY.' });
  }
});

app.listen(PORT, () => {
  console.log(`Golf Caddy running at http://localhost:${PORT}`);
});
