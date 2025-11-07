import { PostureAnalytics } from "@/components/analytics/posture-analytics"

export default function AnalyticsPage() {
  return (
    <div className="container mx-auto p-6">
      <div className="mb-6">
        <h1 className="text-3xl font-bold tracking-tight">Posture Analytics</h1>
        <p className="text-muted-foreground mt-2">
          Real-time insights into your sitting posture and wellness patterns
        </p>
      </div>
      <PostureAnalytics />
    </div>
  )
}

