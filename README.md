# Posture Monitor - AI Wellness Coach

Real-time back-posture monitoring and wellness coaching powered by AWS Bedrock and conversational AI.

## Project Overview

This system uses conversational AI to create a real-time posture monitoring and wellness coaching solution. Sensors mounted on a chair and an IMU on the user capture posture and pressure data, while an AI agent interprets the data and engages users or clinicians in natural conversation, explaining posture patterns, suggesting adjustments, and reminding users to take breaks.

### Data Structure

```json
{
  "timestamp": "2025-11-07T14:22:31Z",
  "acceleration": {
    "x": 0.52,
    "y": -0.16,
    "z": 1.00
  },
  "pressure": {
    "p1": 101.2,
    "p2": 99.8,
    "p3": 102.5,
    "p4": 100.7
  }
}
```

## Architecture

- **Frontend**: Next.js 15 with React 19, TailwindCSS, and Radix UI components
- **Backend**: FastAPI with AWS Bedrock Agents integration
- **AI Agent**: AWS Bedrock Agent using Claude 3.5 Sonnet via inference profile
- **Region**: us-west-2

## Setup

### Prerequisites

- Node.js 20+
- Python 3.13+
- AWS credentials with Bedrock access

### Backend Setup

```bash
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
PYTHONPATH=/Users/anhlam/aws-columbia-hackathon/backend/src uvicorn posture_monitor.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

## Usage

1. **Start Both Servers**:
   - Backend: `http://localhost:8000`
   - Frontend: `http://localhost:3000`

2. **Access the Application**:
   - Open `http://localhost:3000` in your browser
   - The chat interface will load automatically

3. **Chat with the Agent**:
   - Type messages in the chat input
   - Share posture data for analysis
   - Example: "Here's my posture data: acceleration x=0.52, y=-0.16, z=1.00, pressure p1=101.2, p2=99.8, p3=102.5, p4=100.7"

## API Endpoints

### Health Check
```bash
GET http://localhost:8000/api/v1/health/
```

### List Agents
```bash
GET http://localhost:8000/api/v1/agents
```

### Create Session
```bash
POST http://localhost:8000/api/v1/agents/sessions
Content-Type: application/json

{
  "agent_name": "PostureCoachAgent"
}
```

### Chat with Agent
```bash
POST http://localhost:8000/api/v1/agents/chat
Content-Type: application/json

{
  "message": "Hello, how can you help me?",
  "session_id": "optional-session-id",
  "agent_name": "PostureCoachAgent",
  "enable_trace": false
}
```

## Agent Configuration

- **Agent ID**: `XXAP94U8GZ`
- **Agent Alias ID**: `TSTALIASID`
- **Model**: US Claude 3.7 Sonnet (`us.anthropic.claude-3-7-sonnet-20250219-v1:0`)
- **IAM Policy**: `bedrock:*` (Full Bedrock Access)
- **Region**: us-west-2

The agent is configured to:
1. Monitor and analyze posture data from sensors
2. Provide real-time feedback on posture quality
3. Suggest adjustments to improve sitting position
4. Remind users to take breaks and move around
5. Explain posture patterns in conversational language
6. Engage with personalized health insights

## Troubleshooting

### Backend Issues

If you get "resourceNotFoundException" errors:
- Ensure AWS Bedrock model access is enabled for Claude 3.5 Sonnet in us-west-2
- Check that your AWS credentials have proper Bedrock permissions
- Verify the agent is in PREPARED state

### Frontend Issues

If the frontend can't connect to the backend:
- Verify backend is running on port 8000
- Check that CORS is properly configured
- Ensure `.env.local` has correct `NEXT_PUBLIC_API_URL`

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project Structure

```
aws-columbia-hackathon/
├── backend/
│   ├── .env.local                 # AWS credentials
│   ├── requirements.txt           # Python dependencies
│   └── src/posture_monitor/
│       ├── agents/               # Bedrock agent integration
│       ├── api/                  # FastAPI routes
│       ├── core/                 # Configuration and logging
│       └── main.py               # Application entry point
│
├── frontend/
│   ├── .env.local                # Frontend config
│   ├── package.json              # Node dependencies
│   └── src/
│       ├── app/                  # Next.js app directory
│       ├── components/           # React components
│       └── lib/                  # Utilities
│
└── README.md
```

## Development

### Backend Development

The backend uses:
- FastAPI for API framework
- Boto3 for AWS SDK
- Pydantic for data validation
- Structlog for structured logging

### Frontend Development

The frontend uses:
- Next.js 15 with App Router
- React 19
- TailwindCSS for styling
- Radix UI for components
- TypeScript for type safety

## Next Steps

1. **Add Sensor Integration**: Connect real IMU and pressure sensors
2. **Add Tools**: Implement agent tools for data storage and analysis
3. **Add History**: Store conversation and sensor data history
4. **Add Dashboards**: Visualize posture trends over time
5. **Add Notifications**: Real-time alerts for poor posture

## License

MIT

