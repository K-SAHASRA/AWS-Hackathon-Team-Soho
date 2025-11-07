"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { ChartContainer, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart"
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, Legend } from "recharts"
import { AlertCircle, Clock, TrendingUp, Activity } from "lucide-react"

interface PostureAnalytics {
  total_slouch_time_hours: number
  total_slouch_events: number
  pressure_imbalance_left_hours: number
  pressure_imbalance_right_hours: number
  total_pressure_imbalance_events: number
  long_sessions_count: number
  long_sessions_total_hours: number
  events_by_type: Record<string, number>
  events_timeline: Array<{
    event_id: string
    type: string
    start_time: string
    end_time: string
    duration_hours: number
    direction?: string
  }>
}

const COLORS = {
  Slouch: "#ef4444",
  "Pressure Imbalance": "#f59e0b",
  Left: "#3b82f6",
  Right: "#8b5cf6",
}

export function PostureAnalytics() {
  const [analytics, setAnalytics] = useState<PostureAnalytics | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchAnalytics()
  }, [])

  const fetchAnalytics = async () => {
    try {
      setLoading(true)
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/posture/analytics`)
      
      if (!response.ok) {
        throw new Error('Failed to fetch analytics')
      }
      
      const data = await response.json()
      setAnalytics(data)
      setError(null)
    } catch (err) {
      console.error('Error fetching analytics:', err)
      setError(err instanceof Error ? err.message : 'Failed to load analytics')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <Activity className="w-8 h-8 animate-spin mx-auto mb-2" />
          <p className="text-sm text-muted-foreground">Loading posture analytics...</p>
        </div>
      </div>
    )
  }

  if (error || !analytics) {
    return (
      <div className="flex items-center justify-center h-64">
        <Card className="border-destructive">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertCircle className="w-5 h-5" />
              Error Loading Data
            </CardTitle>
            <CardDescription>{error || 'Unable to load analytics'}</CardDescription>
          </CardHeader>
        </Card>
      </div>
    )
  }

  // Prepare data for charts
  const eventTypeData = Object.entries(analytics.events_by_type).map(([name, value]) => ({
    name,
    value,
    fill: COLORS[name as keyof typeof COLORS] || "#64748b"
  }))

  const pressureImbalanceData = [
    {
      direction: "Left",
      hours: analytics.pressure_imbalance_left_hours,
      fill: COLORS.Left
    },
    {
      direction: "Right",
      hours: analytics.pressure_imbalance_right_hours,
      fill: COLORS.Right
    }
  ]

  // Timeline data - group by hour
  const timelineByHour: Record<string, { hour: string; Slouch: number; PressureImbalance: number }> = {}
  
  analytics.events_timeline.forEach(event => {
    const hour = new Date(event.start_time).getHours()
    const hourKey = `${hour.toString().padStart(2, '0')}:00`
    
    if (!timelineByHour[hourKey]) {
      timelineByHour[hourKey] = {
        hour: hourKey,
        Slouch: 0,
        PressureImbalance: 0
      }
    }
    
    if (event.type === "Slouch") {
      timelineByHour[hourKey].Slouch += event.duration_hours
    } else if (event.type === "Pressure Imbalance") {
      timelineByHour[hourKey].PressureImbalance += event.duration_hours
    }
  })
  
  const timelineData = Object.values(timelineByHour).sort((a, b) => 
    a.hour.localeCompare(b.hour)
  )

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Slouch Time</CardTitle>
            <AlertCircle className="h-4 w-4 text-destructive" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics.total_slouch_time_hours.toFixed(1)}h</div>
            <p className="text-xs text-muted-foreground">{analytics.total_slouch_events} events</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pressure Imbalance</CardTitle>
            <TrendingUp className="h-4 w-4 text-warning" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {(analytics.pressure_imbalance_left_hours + analytics.pressure_imbalance_right_hours).toFixed(1)}h
            </div>
            <p className="text-xs text-muted-foreground">{analytics.total_pressure_imbalance_events} events</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Long Sessions</CardTitle>
            <Clock className="h-4 w-4 text-primary" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{analytics.long_sessions_count}</div>
            <p className="text-xs text-muted-foreground">
              {analytics.long_sessions_total_hours.toFixed(1)}h total (≥45 min each)
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Events</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Object.values(analytics.events_by_type).reduce((a, b) => a + b, 0)}
            </div>
            <p className="text-xs text-muted-foreground">All posture events</p>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid gap-4 md:grid-cols-2">
        {/* Event Types Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>Event Types Distribution</CardTitle>
            <CardDescription>Breakdown of posture events by type</CardDescription>
          </CardHeader>
          <CardContent>
            <ChartContainer
              config={{
                value: {
                  label: "Count",
                },
              }}
              className="h-[300px]"
            >
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={eventTypeData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {eventTypeData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} />
                    ))}
                  </Pie>
                  <ChartTooltip content={<ChartTooltipContent />} />
                </PieChart>
              </ResponsiveContainer>
            </ChartContainer>
          </CardContent>
        </Card>

        {/* Pressure Imbalance Direction */}
        <Card>
          <CardHeader>
            <CardTitle>Pressure Imbalance Direction</CardTitle>
            <CardDescription>Left vs Right imbalance duration</CardDescription>
          </CardHeader>
          <CardContent>
            <ChartContainer
              config={{
                hours: {
                  label: "Hours",
                },
              }}
              className="h-[300px]"
            >
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={pressureImbalanceData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="direction" />
                  <YAxis />
                  <ChartTooltip content={<ChartTooltipContent />} />
                  <Bar dataKey="hours" fill="#8884d8" radius={[8, 8, 0, 0]}>
                    {pressureImbalanceData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </ChartContainer>
          </CardContent>
        </Card>
      </div>

      {/* Timeline */}
      <Card>
        <CardHeader>
          <CardTitle>Hourly Event Timeline</CardTitle>
          <CardDescription>Distribution of posture events throughout the day</CardDescription>
        </CardHeader>
        <CardContent>
          <ChartContainer
            config={{
              Slouch: {
                label: "Slouch",
                color: COLORS.Slouch,
              },
              PressureImbalance: {
                label: "Pressure Imbalance",
                color: COLORS["Pressure Imbalance"],
              },
            }}
            className="h-[300px]"
          >
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={timelineData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="hour" />
                <YAxis label={{ value: 'Hours', angle: -90, position: 'insideLeft' }} />
                <ChartTooltip content={<ChartTooltipContent />} />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="Slouch"
                  stroke={COLORS.Slouch}
                  strokeWidth={2}
                  dot={{ r: 4 }}
                  activeDot={{ r: 6 }}
                />
                <Line
                  type="monotone"
                  dataKey="PressureImbalance"
                  stroke={COLORS["Pressure Imbalance"]}
                  strokeWidth={2}
                  dot={{ r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </ChartContainer>
        </CardContent>
      </Card>

      {/* Recent Events Table */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Events</CardTitle>
          <CardDescription>Latest posture events detected</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {analytics.events_timeline.slice(0, 10).map((event) => (
              <div
                key={event.event_id}
                className="flex items-center justify-between border-b pb-2 last:border-0"
              >
                <div className="flex items-center gap-2">
                  <div
                    className="w-3 h-3 rounded-full"
                    style={{
                      backgroundColor: COLORS[event.type as keyof typeof COLORS] || "#64748b"
                    }}
                  />
                  <div>
                    <p className="text-sm font-medium">{event.type}</p>
                    <p className="text-xs text-muted-foreground">
                      {new Date(event.start_time).toLocaleString()}
                      {event.direction && ` - ${event.direction}`}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium">{event.duration_hours.toFixed(2)}h</p>
                  <p className="text-xs text-muted-foreground">duration</p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

