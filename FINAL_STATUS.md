# Posture Monitor - Final Status

## ✅ What's Working

### Backend (Port 8000)
- **Framework**: FastAPI with Python 3.13
- **Agent**: AWS Bedrock Agent configured
  - Agent ID: `XXAP94U8GZ`
  - Alias ID: `TSTALIASID`
  - Model: **Claude 3.7 Sonnet** (`us.anthropic.claude-3-7-sonnet-20250219-v1:0`)
  - Region: us-west-2
- **API Endpoints**:
  - `GET /api/v1/health` - Health check
  - `GET /api/v1/agents` - List agents
  - `POST /api/v1/agents/sessions` - Create session
  - `POST /api/v1/agents/chat` - Chat with agent
  - `GET /docs` - API documentation

### Frontend (Port 3000)
- **Framework**: Next.js 15 with React 19
- **UI**: Modern chat interface with TailwindCSS
- **Features**:
  - Real-time chat with agent
  - Session management
  - Message history
  - Typing indicators
  - Example prompts for sensor data

### AWS Configuration
- **IAM Role**: `PostureMonitorBedrockAgentRole`
- **Permissions**: Most permissive Bedrock policy applied
  - `bedrock:InvokeModel`
  - `bedrock:InvokeModelWithResponseStream`
  - `bedrock:GetInferenceProfile`
  - Access to all inference profiles

## ⚠️ Known Issues

### Session Continuity
- **Issue**: Agent responds to first message but may fail on subsequent messages in the same session
- **Root Cause**: Unlike province repo which creates new sessions for each request, we're trying to maintain session state
- **Workaround**: Create new session for each message (like province does)
- **To Fix**: Either:
  1. Follow province pattern and create fresh sessions per message
  2. Investigate Bedrock session state management
  3. Consider implementing Strands SDK for better session handling

### Model Selection
- **Attempted**: Claude Sonnet 4 (`us.anthropic.claude-sonnet-4-20250514-v1:0`)
- **Status**: Profile exists but returns `resourceNotFoundException` 
- **Currently Using**: Claude 3.7 Sonnet (works reliably for first message)
- **Note**: The global inference profile had issues, US-specific profiles work better

## 🎯 Next Steps

1. **Fix Session Continuity**:
   - Option A: Follow province pattern - create new session per request
   - Option B: Debug Bedrock session state
   - Option C: Implement Strands SDK

2. **Test Claude Sonnet 4**:
   - Verify model access in AWS Console
   - Test with different profile ARNs
   - Check if first-time Anthropic users need approval

3. **Add Agent Tools**:
   - Data storage tool for posture history
   - Break reminder scheduler
   - Posture analysis visualization

4. **Add Sensor Integration**:
   - Real IMU sensor connection
   - Chair pressure sensor integration
   - Real-time data streaming

## 📁 Project Structure

```
aws-columbia-hackathon/
├── backend/
│   ├── .env.local                 # AWS credentials
│   ├── requirements.txt           # Python dependencies
│   └── src/posture_monitor/
│       ├── agents/               # Bedrock agent integration
│       │   ├── agent_service.py  # Agent registration & management
│       │   └── bedrock_agent_client.py  # AWS Bedrock client
│       ├── api/                  # FastAPI routes
│       │   └── v1/
│       │       ├── agents.py     # Agent chat endpoints
│       │       └── health.py     # Health check
│       ├── core/                 # Configuration
│       └── main.py               # App entry point
│
├── frontend/
│   ├── .env.local                # API URL config
│   ├── package.json              # Dependencies
│   └── src/
│       ├── app/                  # Next.js app
│       ├── components/           # React components
│       │   ├── posture-monitor-app.tsx  # Main app
│       │   └── ui/               # UI components
│       └── lib/                  # Utilities
│
├── README.md                     # Documentation
└── START_SERVERS.sh             # Start script

```

## 🚀 How to Run

### Start Both Servers
```bash
# Backend
cd backend
source venv/bin/activate
PYTHONPATH=$PWD/src uvicorn posture_monitor.main:app --host 0.0.0.0 --port 8000 --reload

# Frontend (in new terminal)
cd frontend
npm run dev
```

### Access
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 🧪 Testing

### Test Agent Chat
```bash
curl -X POST http://localhost:8000/api/v1/agents/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "agent_name": "PostureCoachAgent"}'
```

### Test with Posture Data
```bash
curl -X POST http://localhost:8000/api/v1/agents/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "My posture data: acceleration x=0.52, y=-0.16, z=1.00, pressure p1=101.2, p2=99.8, p3=102.5, p4=100.7",
    "agent_name": "PostureCoachAgent"
  }'
```

## 📝 Lessons Learned

1. **Inference Profiles**: Global profiles may not work - use US-specific regional profiles
2. **IAM Permissions**: Bedrock requires very permissive policies for inference profiles
3. **Session Management**: Province creates fresh sessions per request rather than maintaining long-running sessions
4. **Model Access**: Some models like Sonnet 4 may require additional approval or have availability issues
5. **TailwindCSS v4**: Requires `@tailwindcss/postcss` package, not just `tailwindcss`

## 🔧 Configuration Files

### Backend `.env.local`
```env
AWS_ACCESS_KEY_ID=<your-key>
AWS_SECRET_ACCESS_KEY=<your-secret>
AWS_REGION=us-west-2
```

### Frontend `.env.local`
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📚 References

- Province repo: `/Users/anhlam/province` - Reference implementation
- AWS Bedrock Agents: https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
- Strands SDK: https://github.com/strandsai/strands-python

