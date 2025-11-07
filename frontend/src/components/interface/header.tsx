"use client";

import { Activity } from "lucide-react";

export function Header() {
  return (
    <header className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <div className="p-2 bg-[#2d9d9b] rounded-lg">
          <Activity className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-lg font-semibold text-[#0f1d1d]">
            Posture Monitor
          </h1>
          <p className="text-xs text-gray-500">
            AI-powered wellness coaching
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <div className="text-xs text-gray-400 px-3 py-1 bg-gray-50 rounded-md">
          Real-time Monitoring
        </div>
      </div>
    </header>
  );
}
