# 🧪 Test Questions for Posture Coach Agent

## ✅ Agent Tool Usage: CONFIRMED
The agent is **actively using real tools** to fetch data from DynamoDB. Every response includes fresh, real-time data.

---

## 📋 How to Test

1. Open frontend at **http://localhost:3000**
2. Type any question below in the chat
3. Verify the response includes **specific numbers/data** (not generic advice)
4. Check that values change if DynamoDB data changes

---

## 🎯 Test Questions by Category

### Category 1: Current Posture Status
**These questions trigger: `Get Current Posture Status` tool**

#### Question 1:
```
What is my current posture?
```

**Expected Response Should Include:**
- ✅ Current status: "neutral", "slouch", or "good"
- ✅ Tilt angle (e.g., "17.03 degrees")
- ✅ Specific pressure readings (P1, P2, P3, P4)
- ✅ Duration in current state (e.g., "5 minutes")
- ✅ Alert level: "none", "warning", or "critical"

**Example Response:**
> "Your current posture is neutral with a tilt angle of 17.0 degrees. You've been maintaining this posture for the last 5 minutes. Your pressure distribution shows P1: 129.84, P2: 227.4, P3: 174.01, P4: 2.6. Your alert level is 'none', which means no immediate correction needed."

---

#### Question 2:
```
How is my posture right now? Give me specific numbers.
```

**Expected Response Should Include:**
- ✅ All pressure readings with actual values
- ✅ Acceleration values (X, Y, Z)
- ✅ Exact tilt angle
- ✅ Timestamp of data
- ✅ Weight distribution analysis

**Example Response:**
> "Your current posture status is neutral. Here are the specific numbers:
> 
> Pressure readings:
> - P1: 129.84
> - P2: 227.4
> - P3: 174.01
> - P4: 2.6
> 
> Acceleration:
> - X: -239.04
> - Y: 74.91
> - Z: 51.56
> 
> Tilt angle: 17.03 degrees
> Data timestamp: 2025-11-07T06:05:35Z"

---

#### Question 3:
```
Am I slouching?
```

**Expected Response Should Include:**
- ✅ Yes/No based on actual sensor data
- ✅ Current tilt angle
- ✅ Explanation using real pressure readings
- ✅ Whether it's within normal range

**Example Response:**
> "No, you are not currently slouching. Your posture is classified as 'neutral' with a forward tilt of 17 degrees, which is within an acceptable range. Your pressure distribution is relatively balanced across the seat."

---

### Category 2: Posture History
**These questions trigger: `Get Posture History` tool**

#### Question 4:
```
Show me my posture events from today
```

**Expected Response Should Include:**
- ✅ Total number of events
- ✅ Breakdown by type (Slouch, Pressure Imbalance)
- ✅ Duration of each event type
- ✅ Specific timestamps
- ✅ Left vs Right imbalance statistics

**Example Response:**
> "I've analyzed your posture events from today (November 7, 2025). Here's what I found:
> 
> Summary:
> - 9 total events: 3 slouch events and 6 pressure imbalances
> - Your slouch events averaged 13+ hours each
> - Pressure imbalances: 3 left-sided, 3 right-sided
> - Longest event: Slouch lasting 15.85 hours
> 
> Key patterns:
> - Events started at 01:46:04 and continued throughout the day
> - You had overlapping posture issues
> - More time with left-sided imbalance (19 hours vs 7 hours right)"

---

#### Question 5:
```
How many times did I slouch today?
```

**Expected Response Should Include:**
- ✅ Exact count of slouch events
- ✅ Total duration in hours
- ✅ Average duration per event
- ✅ Comparison to pressure imbalances

**Example Response:**
> "You had 3 slouch events today, totaling 41.58 hours. On average, each slouch event lasted about 13.86 hours. This is significant - you also had 6 pressure imbalance events for comparison."

---

#### Question 6:
```
What were my posture problems yesterday?
```

**Expected Response Should Include:**
- ✅ List of events (even if none)
- ✅ Event types and durations
- ✅ Time-based analysis
- ✅ Patterns or trends

**Example Response:**
> "Based on the data, I can see 9 posture events from November 7th. These include multiple slouching periods and pressure imbalances throughout the day. Would you like me to focus on a specific time period or type of issue?"

---

### Category 3: Recommendations
**These questions trigger: `Get Personalized Recommendations` tool (which uses both Current Status + History)**

#### Question 7:
```
What should I do to improve my posture?
```

**Expected Response Should Include:**
- ✅ Immediate actions (priority-based)
- ✅ Specific exercises with durations
- ✅ Ergonomic adjustments
- ✅ Break schedule recommendation
- ✅ Reasoning based on current data

**Example Response:**
> "Based on your current neutral posture and recent history, here are my recommendations:
> 
> Immediate Actions:
> 1. [HIGH] Sit upright and align your spine - you have a 17° forward tilt
> 2. [MEDIUM] Take a 5-minute standing break
> 
> Exercises:
> • Chin Tucks: 10 reps, hold 5 seconds each (every 2 hours)
> • Shoulder Blade Squeezes: 10 reps (every hour)
> • Cat-Cow Stretch: 3 minutes (every 2 hours)
> 
> Ergonomic Adjustments:
> • Adjust chair height - feet flat, thighs parallel to ground
> • Center monitor at eye level
> • Use lumbar support cushion
> 
> Break Schedule:
> • Take breaks every 45 minutes
> • Each break: 5 minutes
> • Next break in: 30 minutes"

---

#### Question 8:
```
I have back pain. What exercises should I do?
```

**Expected Response Should Include:**
- ✅ Analysis of current posture contributing to pain
- ✅ Specific exercises tailored to issues found
- ✅ Immediate relief suggestions
- ✅ Long-term improvement plan
- ✅ Based on actual sensor data

**Example Response:**
> "I can see from your data that you've been sitting for extended periods with some slouching detected. Here are exercises to help:
> 
> For Immediate Relief:
> 1. Stand and take a 5-minute break now
> 2. Do gentle stretches
> 
> Regular Exercises (based on your posture patterns):
> • Chin Tucks - addresses forward head posture
> • Shoulder Blade Squeezes - counteracts slouching
> • Cat-Cow Stretch - relieves lower back tension
> 
> Your pressure readings show more weight on the right side, so also focus on:
> • Hip flexor stretches
> • Core strengthening
> 
> Based on your sitting time, I recommend breaks every 45 minutes."

---

#### Question 9:
```
When should I take my next break?
```

**Expected Response Should Include:**
- ✅ Recommended break interval
- ✅ Break duration
- ✅ Time until next break
- ✅ Reason based on sitting patterns

**Example Response:**
> "Based on your posture patterns, you should take breaks every 45 minutes for 5 minutes each. Your next break should be in approximately 30 minutes. This will help prevent the long uninterrupted sitting sessions I see in your history."

---

### Category 4: Multi-Tool Questions
**These questions trigger MULTIPLE tools**

#### Question 10:
```
Analyze my posture and give me a complete report
```

**Expected Response Should Include:**
- ✅ Current status with numbers
- ✅ Historical patterns
- ✅ Personalized recommendations
- ✅ Summary of all findings

**Example Response:**
> "Complete Posture Report:
> 
> Current Status:
> - Position: Neutral
> - Tilt: 17.03°
> - Pressure: Right-side weighted
> - Duration: 5 minutes in current state
> - Alert: None
> 
> Today's History:
> - 9 total events (3 slouch, 6 imbalance)
> - 41.58 hours of slouching
> - Pressure issues: 3 left, 3 right
> 
> Recommendations:
> [See detailed recommendations from Question 7]
> 
> Overall Assessment:
> Your current posture is acceptable, but your history shows extended periods of poor posture. Focus on taking regular breaks and maintaining upright position."

---

#### Question 11:
```
Am I sitting correctly? Should I change anything?
```

**Expected Response Should Include:**
- ✅ Current posture assessment
- ✅ Specific issues identified from sensors
- ✅ Immediate corrections needed
- ✅ Data-driven reasoning

**Example Response:**
> "Your current sitting posture is mostly neutral (17° tilt), but here's what you should change:
> 
> Current Issues:
> 1. Weight Distribution: More pressure on right side (P2: 227.4 vs P4: 2.6)
> 2. Slight Forward Lean: 17° is acceptable but could be better
> 
> Immediate Changes:
> 1. Shift weight to center - distribute evenly across seat
> 2. Sit slightly more upright
> 3. Adjust chair so feet are flat
> 
> Your history shows extended slouching, so maintaining this neutral position is important."

---

#### Question 12:
```
How has my posture been? Give me insights.
```

**Expected Response Should Include:**
- ✅ Time-based analysis
- ✅ Frequency of issues
- ✅ Trends (improving/worsening)
- ✅ Most problematic times
- ✅ Specific metrics

**Example Response:**
> "Posture Insights for Today:
> 
> Timeline:
> - First event: 01:46 (pressure imbalance)
> - Continuous issues throughout day
> - Most active period: Morning through afternoon
> 
> Patterns:
> - 3 major slouching episodes (avg 13.86 hrs each)
> - 6 pressure imbalances
> - Left-leaning tendency (19 hours vs 7 hours right)
> 
> Current State:
> - Now: Neutral posture (improvement!)
> - Tilt: 17.03°
> - Been stable for 5 minutes
> 
> Recommendations:
> - Continue current neutral position
> - Take regular breaks to prevent long sessions
> - Focus on maintaining even weight distribution"

---

## 🔍 Verification Checklist

For each response, verify:

- [ ] **Contains specific numbers** (not generic advice)
- [ ] **References actual sensor data** (tilt angles, pressure values, timestamps)
- [ ] **Uses real event data** (actual event counts, durations, times)
- [ ] **Provides data-driven reasoning** ("Based on your X reading...")
- [ ] **Includes timestamps or durations** from DynamoDB
- [ ] **Different from generic health advice** (personalized to YOUR data)

---

## ❌ Red Flags (Agent NOT using tools)

If you see these, the agent might NOT be using tools:

- ❌ Generic advice without specific numbers
- ❌ No mention of pressure readings or tilt angles
- ❌ No specific event counts or durations
- ❌ Responses that could apply to anyone
- ❌ No timestamps mentioned
- ❌ Same response regardless of actual data

**Example of BAD response (not using tools):**
> "Good posture is important for your health. Try to sit up straight, take regular breaks, and adjust your chair. Consider doing stretches every hour."

This is generic advice, not data-driven!

---

## 🎯 Expected Tool Usage

| Question Type | Tools Called | Expected Data |
|--------------|-------------|---------------|
| "Current posture?" | Current Status | Tilt angle, pressures, timestamp |
| "Posture events?" | History | Event count, durations, types |
| "What should I do?" | Current + History + Recommendations | Actions, exercises, schedule |
| "Am I slouching?" | Current Status | Status classification, tilt |
| "How many times?" | History | Counts, totals, averages |

---

## 🧪 Quick Test Script

Copy and paste these 5 questions in order:

```
1. What is my current posture?
2. How many posture events did I have today?
3. What should I do to improve?
4. Am I slouching right now?
5. When should I take my next break?
```

**All 5 should include specific data from your DynamoDB tables!**

---

## 📊 Data Source Verification

The agent's responses pull from:

1. **PostureData table** (for current status):
   - Latest sensor reading
   - Timestamp: 2025-11-07T06:05:35Z
   - Tilt: 17.03°
   - Pressure: {p1: 129.84, p2: 227.4, p3: 174.01, p4: 2.6}

2. **PostureEvents table** (for history):
   - 9 total events
   - 3 Slouch events
   - 6 Pressure Imbalance events
   - Various timestamps throughout Nov 7

3. **Calculated Recommendations** (based on above):
   - Generated from current + historical analysis
   - Personalized to your patterns

---

## ✅ Success Criteria

Your agent is working correctly if:

1. ✅ Every response includes **specific numbers** from DynamoDB
2. ✅ Responses change when DynamoDB data changes
3. ✅ Agent references **actual timestamps and durations**
4. ✅ Recommendations are **based on your data**, not generic
5. ✅ You can verify the numbers match your DynamoDB tables

---

## 🚀 Advanced Testing

### Test 1: Data Consistency
Ask the same question twice - should get same data (proves it's from DB, not random)

### Test 2: Specific Values
Ask "What is my tilt angle?" - should return exactly "17.03 degrees" (from DB)

### Test 3: Event Counts
Ask "How many slouch events?" - should return exactly "3" (from DB)

### Test 4: Time-based
Ask "When was my last posture event?" - should give actual timestamp from DB

---

## 📝 Notes

- **Mock Data**: Currently using mock sensor data in DynamoDB
- **Real Sensors**: When real sensors connect, same questions will work with live data
- **No Changes Needed**: Agent automatically adapts to new data in DynamoDB
- **Refresh**: Agent fetches fresh data on every question (no caching)

---

**Last Updated**: November 7, 2025  
**Agent**: PostureCoachAgent (XXAP94U8GZ)  
**Tools**: Phase 1 (3 tools deployed and verified)

