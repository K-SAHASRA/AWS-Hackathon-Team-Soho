# 🛠️ Proposed Tools for Posture Coach Agent

## Overview

This document outlines the **action tools** (AWS Bedrock Agent Action Groups) that will enable the Posture Coach Agent to interact with real-time posture data, provide intelligent analysis, and deliver personalized recommendations.

Currently we have:
- ✅ Real-time posture data in DynamoDB (`PostureEvents`, `PostureData`)
- ✅ Working Bedrock agent (Claude 3.7 Sonnet)
- ✅ Analytics dashboard with visualizations
- ✅ Backend API endpoints for data retrieval

**What we need:** Tools that allow the agent to actively query, interpret, and act on posture data during conversations.

---

## 🎯 Tool Categories

### 1. **Data Query Tools**
Tools for retrieving and filtering posture data

### 2. **Analysis Tools**
Tools for interpreting and analyzing posture patterns

### 3. **Recommendation Tools**
Tools for generating personalized health advice

### 4. **Action Tools**
Tools for setting reminders and tracking goals

---

## 📋 Proposed Tools

### **Tool 1: Get Current Posture Status**
**Priority:** 🔴 HIGH

**Purpose:** Get the user's most recent posture data and current sitting status

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "time_window_minutes": "number (default: 5)"
}
```

**Output Schema:**
```json
{
  "current_status": "slouch | neutral | good | pressure_imbalance",
  "duration_in_current_state_minutes": "number",
  "current_pressure": {
    "p1": "number",
    "p2": "number", 
    "p3": "number",
    "p4": "number"
  },
  "current_acceleration": {
    "x": "number",
    "y": "number",
    "z": "number"
  },
  "tilt_angle": "number",
  "timestamp": "ISO8601 string",
  "alert_level": "none | warning | critical"
}
```

**Use Cases:**
- "How is my posture right now?"
- "Am I slouching?"
- "What's my current sitting position?"

**API Endpoint:** `GET /api/v1/posture/current-status`

---

### **Tool 2: Get Posture History**
**Priority:** 🔴 HIGH

**Purpose:** Retrieve historical posture events for analysis

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "start_date": "ISO8601 string (optional)",
  "end_date": "ISO8601 string (optional)",
  "event_types": "array of strings (optional): ['Slouch', 'Pressure Imbalance', 'Long Session']",
  "limit": "number (default: 50)"
}
```

**Output Schema:**
```json
{
  "events": [
    {
      "event_id": "string",
      "type": "string",
      "start_time": "ISO8601 string",
      "end_time": "ISO8601 string",
      "duration_hours": "number",
      "direction": "string (optional)"
    }
  ],
  "total_count": "number",
  "date_range": {
    "start": "ISO8601 string",
    "end": "ISO8601 string"
  }
}
```

**Use Cases:**
- "Show me my posture events from today"
- "How many times did I slouch this week?"
- "What were my posture problems yesterday?"

**API Endpoint:** `GET /api/v1/posture/history`

---

### **Tool 3: Analyze Posture Patterns**
**Priority:** 🟡 MEDIUM

**Purpose:** Identify trends and patterns in user's posture behavior

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "time_period": "string: 'today' | 'week' | 'month'",
  "analysis_type": "string: 'trends' | 'problematic_hours' | 'improvements' | 'all'"
}
```

**Output Schema:**
```json
{
  "summary": {
    "total_sitting_hours": "number",
    "total_slouch_hours": "number",
    "total_imbalance_hours": "number",
    "longest_session_hours": "number"
  },
  "trends": {
    "slouch_trend": "improving | worsening | stable",
    "imbalance_trend": "improving | worsening | stable",
    "most_problematic_hours": ["string array of hours"],
    "best_hours": ["string array of hours"]
  },
  "insights": [
    {
      "type": "warning | info | positive",
      "message": "string",
      "severity": "low | medium | high"
    }
  ]
}
```

**Use Cases:**
- "How has my posture been this week?"
- "When do I slouch the most?"
- "Am I improving?"
- "What are my problem times?"

**API Endpoint:** `POST /api/v1/posture/analyze-patterns`

---

### **Tool 4: Get Personalized Recommendations**
**Priority:** 🔴 HIGH

**Purpose:** Generate specific, actionable recommendations based on user's posture data

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "focus_area": "string (optional): 'slouch' | 'imbalance' | 'breaks' | 'all'",
  "time_context": "string: 'now' | 'today' | 'general'"
}
```

**Output Schema:**
```json
{
  "immediate_actions": [
    {
      "priority": "high | medium | low",
      "action": "string",
      "reason": "string",
      "expected_benefit": "string"
    }
  ],
  "exercises": [
    {
      "name": "string",
      "description": "string",
      "duration_minutes": "number",
      "frequency": "string"
    }
  ],
  "ergonomic_adjustments": [
    {
      "item": "string (e.g., 'chair height')",
      "current_issue": "string",
      "suggested_adjustment": "string"
    }
  ],
  "break_schedule": {
    "recommended_interval_minutes": "number",
    "break_duration_minutes": "number",
    "next_break_in_minutes": "number"
  }
}
```

**Use Cases:**
- "What should I do to improve my posture?"
- "Give me exercises for my back"
- "How should I adjust my chair?"
- "When should I take my next break?"

**API Endpoint:** `POST /api/v1/posture/recommendations`

---

### **Tool 5: Calculate Health Metrics**
**Priority:** 🟡 MEDIUM

**Purpose:** Compute health scores and wellness metrics

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "time_period": "string: 'today' | 'week' | 'month'",
  "metrics": "array of strings (optional): ['posture_score', 'balance_score', 'movement_score', 'overall_health']"
}
```

**Output Schema:**
```json
{
  "posture_score": {
    "value": "number (0-100)",
    "grade": "string (A-F)",
    "change_from_previous": "number (percentage)"
  },
  "balance_score": {
    "value": "number (0-100)",
    "left_right_ratio": "number",
    "grade": "string (A-F)"
  },
  "movement_score": {
    "value": "number (0-100)",
    "breaks_taken": "number",
    "recommended_breaks": "number"
  },
  "overall_health": {
    "value": "number (0-100)",
    "status": "excellent | good | fair | poor",
    "top_concern": "string"
  }
}
```

**Use Cases:**
- "What's my posture score?"
- "How healthy is my sitting behavior?"
- "Rate my posture today"
- "How do I compare to last week?"

**API Endpoint:** `GET /api/v1/posture/health-metrics`

---

### **Tool 6: Set Posture Goals**
**Priority:** 🟢 LOW

**Purpose:** Allow users to set and track posture improvement goals

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "goal_type": "string: 'reduce_slouch' | 'improve_balance' | 'take_breaks' | 'custom'",
  "target_value": "number",
  "target_date": "ISO8601 string (optional)",
  "reminder_enabled": "boolean"
}
```

**Output Schema:**
```json
{
  "goal_id": "string",
  "goal_type": "string",
  "target_value": "number",
  "current_value": "number",
  "progress_percentage": "number",
  "status": "not_started | in_progress | achieved | overdue",
  "created_at": "ISO8601 string",
  "estimated_completion": "ISO8601 string"
}
```

**Use Cases:**
- "Set a goal to reduce my slouch time"
- "I want to take more breaks"
- "Help me improve my posture score to 80"

**API Endpoint:** `POST /api/v1/posture/goals`

---

### **Tool 7: Schedule Break Reminder**
**Priority:** 🟡 MEDIUM

**Purpose:** Set up break reminders based on sitting time

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "interval_minutes": "number",
  "break_duration_minutes": "number",
  "reminder_type": "string: 'notification' | 'email' | 'both'",
  "active_hours": {
    "start": "string (HH:MM)",
    "end": "string (HH:MM)"
  }
}
```

**Output Schema:**
```json
{
  "reminder_id": "string",
  "interval_minutes": "number",
  "next_break_time": "ISO8601 string",
  "status": "active | paused",
  "breaks_scheduled_today": "number"
}
```

**Use Cases:**
- "Remind me to take breaks every 45 minutes"
- "Set up a break schedule"
- "When is my next break?"

**API Endpoint:** `POST /api/v1/posture/reminders`

---

### **Tool 8: Compare to Baseline**
**Priority:** 🟢 LOW

**Purpose:** Compare current posture behavior to user's baseline or population average

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "comparison_type": "string: 'personal_baseline' | 'population_average' | 'both'",
  "time_period": "string: 'today' | 'week' | 'month'"
}
```

**Output Schema:**
```json
{
  "personal_comparison": {
    "baseline_period": "ISO8601 date range",
    "slouch_change_percentage": "number",
    "imbalance_change_percentage": "number",
    "overall_change": "improved | worsened | similar"
  },
  "population_comparison": {
    "slouch_percentile": "number (0-100)",
    "imbalance_percentile": "number (0-100)",
    "break_frequency_percentile": "number (0-100)",
    "overall_ranking": "top_10 | above_average | average | below_average"
  },
  "insights": ["string array"]
}
```

**Use Cases:**
- "How do I compare to others?"
- "Am I better than my baseline?"
- "Where do I rank?"

**API Endpoint:** `POST /api/v1/posture/compare`

---

### **Tool 9: Get Real-Time Alerts**
**Priority:** 🟡 MEDIUM

**Purpose:** Check for active posture alerts and warnings

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "alert_types": "array of strings (optional): ['slouch', 'imbalance', 'long_session']"
}
```

**Output Schema:**
```json
{
  "active_alerts": [
    {
      "alert_id": "string",
      "type": "slouch | imbalance | long_session",
      "severity": "low | medium | high | critical",
      "message": "string",
      "duration_minutes": "number",
      "action_required": "string",
      "started_at": "ISO8601 string"
    }
  ],
  "alert_count": "number",
  "highest_severity": "string"
}
```

**Use Cases:**
- "Do I have any posture alerts?"
- "Am I sitting too long?"
- "What's wrong with my posture?"

**API Endpoint:** `GET /api/v1/posture/alerts`

---

### **Tool 10: Generate Posture Report**
**Priority:** 🟢 LOW

**Purpose:** Create a comprehensive posture report for a time period

**Input Schema:**
```json
{
  "user_id": "string (optional)",
  "report_period": "string: 'daily' | 'weekly' | 'monthly'",
  "start_date": "ISO8601 string (optional)",
  "format": "string: 'summary' | 'detailed'"
}
```

**Output Schema:**
```json
{
  "report_id": "string",
  "period": {
    "start": "ISO8601 string",
    "end": "ISO8601 string"
  },
  "summary": {
    "total_sitting_time_hours": "number",
    "posture_score": "number",
    "top_issues": ["string array"],
    "improvements": ["string array"]
  },
  "detailed_metrics": {
    "slouch_events": "number",
    "slouch_total_hours": "number",
    "imbalance_events": "number",
    "imbalance_total_hours": "number",
    "long_sessions": "number",
    "average_session_length_minutes": "number"
  },
  "recommendations": ["string array"],
  "next_steps": ["string array"]
}
```

**Use Cases:**
- "Give me my weekly posture report"
- "How did I do this month?"
- "Generate my daily summary"

**API Endpoint:** `POST /api/v1/posture/reports`

---

## 🚀 Implementation Priority

### Phase 1: Essential Tools (Implement First)
1. ✅ **Get Current Posture Status** - Core real-time awareness
2. ✅ **Get Posture History** - Basic data retrieval
3. ✅ **Get Personalized Recommendations** - Core value proposition

### Phase 2: Analysis & Intelligence (Week 2)
4. ⏱️ **Analyze Posture Patterns** - Pattern recognition
5. ⏱️ **Calculate Health Metrics** - Scoring system
6. ⏱️ **Get Real-Time Alerts** - Proactive monitoring

### Phase 3: Engagement & Tracking (Week 3)
7. 📅 **Schedule Break Reminder** - User engagement
8. 📅 **Set Posture Goals** - Goal tracking
9. 📅 **Compare to Baseline** - Progress tracking
10. 📅 **Generate Posture Report** - Comprehensive reporting

---

## 🔧 Technical Implementation

### AWS Bedrock Agent Action Groups

Each tool will be implemented as an **Action Group** in AWS Bedrock Agents with:

1. **OpenAPI Schema Definition**
   - Define the tool's inputs, outputs, and behavior
   - Register with Bedrock Agent

2. **Lambda Function (or API Gateway)**
   - FastAPI endpoint that implements the tool logic
   - Accesses DynamoDB for data
   - Returns structured JSON response

3. **Agent Configuration**
   - Link Action Group to agent
   - Test and validate tool execution

### Example Action Group Structure

```yaml
ActionGroup:
  Name: get-current-posture-status
  Description: Retrieves the user's current posture status and recent sensor data
  ActionGroupExecutor:
    Lambda: arn:aws:lambda:us-west-2:xxx:function:posture-tools
  ApiSchema:
    Payload: |
      {
        "openapi": "3.0.0",
        "paths": {
          "/current-status": {
            "get": {
              "operationId": "getCurrentPostureStatus",
              "parameters": [...],
              "responses": {...}
            }
          }
        }
      }
```

---

## 💡 Example Conversations with Tools

### Scenario 1: User asks about current posture
**User:** "How's my posture right now?"

**Agent Actions:**
1. Calls `Get Current Posture Status`
2. Receives: `{"current_status": "slouch", "duration_in_current_state_minutes": 23, "tilt_angle": 25}`
3. Calls `Get Personalized Recommendations` with `time_context: "now"`

**Agent Response:** 
> "I see you've been slouching for the past 23 minutes with a forward tilt of 25 degrees. This is putting strain on your lower back. I recommend:
> 
> 1. **Immediate Action:** Sit back in your chair and align your spine
> 2. **Chair Adjustment:** Raise your chair slightly so your feet are flat on the floor
> 3. **Break Reminder:** You should take a 5-minute break soon to stretch
> 
> Would you like me to show you some quick stretches?"

---

### Scenario 2: User wants weekly analysis
**User:** "How has my posture been this week?"

**Agent Actions:**
1. Calls `Get Posture History` with `time_period: "week"`
2. Calls `Analyze Posture Patterns` with `time_period: "week"`
3. Calls `Calculate Health Metrics` with `time_period: "week"`

**Agent Response:**
> "Here's your weekly posture summary:
> 
> **Overall Score:** 73/100 (Good) - Up 5 points from last week! 🎉
> 
> **Key Stats:**
> - Total sitting time: 42 hours
> - Slouch events: 12 (down from 18 last week)
> - Most problematic time: 2-4 PM
> 
> **Trends:**
> - ✅ Your slouch time decreased by 35%
> - ⚠️ Pressure imbalance increased slightly (left lean)
> - ✅ You're taking more breaks
> 
> **This Week's Wins:** You've been more consistent with breaks and your morning posture is excellent!
> 
> **Area to Focus:** Try to maintain good posture in the afternoon when you tend to slouch more."

---

### Scenario 3: User needs actionable advice
**User:** "My back hurts. What should I do?"

**Agent Actions:**
1. Calls `Get Current Posture Status`
2. Calls `Get Posture History` with `time_period: "today"`
3. Calls `Get Personalized Recommendations` with `focus_area: "all"`
4. Calls `Schedule Break Reminder`

**Agent Response:**
> "I'm sorry you're experiencing back pain. Looking at your data, I see you've been sitting for 4 hours straight with significant slouching. Here's what you should do:
> 
> **Right Now:**
> 1. Stand up and take a 5-minute break
> 2. Do these stretches: [lists exercises]
> 3. When you return, adjust your chair height
> 
> **For Today:**
> - I've set reminders to take breaks every 45 minutes
> - Try to sit upright with back support
> - Consider using a lumbar cushion
> 
> **This Week:**
> - Schedule 10-minute stretch sessions 2x per day
> - Work on strengthening your core
> 
> If the pain persists, please consult a healthcare professional. Would you like me to track your pain levels?"

---

## 📊 Benefits of These Tools

### For the Agent:
- ✅ Real-time data access
- ✅ Contextual awareness
- ✅ Personalized responses
- ✅ Actionable recommendations
- ✅ Proactive monitoring

### For the User:
- ✅ Immediate posture feedback
- ✅ Data-driven insights
- ✅ Personalized coaching
- ✅ Progress tracking
- ✅ Health improvement

### For the System:
- ✅ Scalable architecture
- ✅ Modular tool design
- ✅ Easy to test and maintain
- ✅ Extensible for new features

---

## 🎯 Success Metrics

Track these to measure tool effectiveness:
- Tool usage frequency
- User engagement with recommendations
- Posture improvement scores
- User satisfaction ratings
- Tool response times
- Error rates

---

## 📝 Next Steps

1. ✅ Review and approve tool specifications
2. ⏱️ Implement Phase 1 tools (Priority HIGH)
3. ⏱️ Create OpenAPI schemas for Action Groups
4. ⏱️ Develop backend API endpoints
5. ⏱️ Configure Bedrock Agent Action Groups
6. ⏱️ Test tool execution and responses
7. ⏱️ Monitor and optimize based on usage

---

## 🔗 Related Documentation

- [AWS Bedrock Agents Action Groups](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-action-groups.html)
- [OpenAPI 3.0 Specification](https://swagger.io/specification/)
- Backend API: `backend/src/posture_monitor/api/v1/posture_data.py`
- DynamoDB Tables: `PostureEvents`, `PostureData`

---

**Created:** November 7, 2025  
**Status:** Proposed (Awaiting Implementation)  
**Next Review:** After Phase 1 implementation

