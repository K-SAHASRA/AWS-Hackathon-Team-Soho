"use client";

import { useState, useRef, useEffect } from "react";
import { Header } from "./header";
import { Chat } from "../chat/chat";
import { PostureAnalytics } from "../analytics/posture-analytics";

interface InterfaceLayoutProps {
  userId?: string;
}

export function InterfaceLayout({ userId }: InterfaceLayoutProps) {
  const [visualizationWidth, setVisualizationWidth] = useState(800);
  const [chatWidth, setChatWidth] = useState(500);
  const [isResizing, setIsResizing] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const handleChatResizeStart = (e: React.MouseEvent) => {
    e.preventDefault();
    setIsResizing(true);
  };

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isResizing || !containerRef.current) return;

      const containerRect = containerRef.current.getBoundingClientRect();
      const newChatWidth = containerRect.right - e.clientX;

      const minChatWidth = 300;
      const maxChatWidth = containerRect.width * 0.67;

      if (newChatWidth >= minChatWidth && newChatWidth <= maxChatWidth) {
        setChatWidth(newChatWidth);
      }
    };

    const handleMouseUp = () => {
      setIsResizing(false);
    };

    if (isResizing) {
      document.addEventListener("mousemove", handleMouseMove);
      document.addEventListener("mouseup", handleMouseUp);
      document.body.style.cursor = "col-resize";
      document.body.style.userSelect = "none";
    }

    return () => {
      document.removeEventListener("mousemove", handleMouseMove);
      document.removeEventListener("mouseup", handleMouseUp);
      document.body.style.cursor = "";
      document.body.style.userSelect = "";
    };
  }, [isResizing]);

  return (
    <div className="h-full overflow-hidden bg-[#fdfaf4]">
      <div className="flex flex-col h-full">
        {/* Header */}
        <Header />

        {/* Main Content Area */}
        <div
          ref={containerRef}
          className="flex flex-1 h-full relative min-h-0 overflow-hidden"
        >
          {/* Visualization Panel (Left) - Real Analytics */}
          <div className="flex-1 min-w-0 relative h-full bg-[#fdfaf4] border-r border-gray-200 overflow-y-auto">
            <div className="p-6">
              <PostureAnalytics />
            </div>
          </div>

          {/* Resize Handle */}
          <div
            className="absolute top-0 h-full w-3 cursor-col-resize group z-50 flex items-center justify-center hover:bg-gray-100/50 transition-colors"
            style={{ right: `${chatWidth}px` }}
            onMouseDown={handleChatResizeStart}
          >
            <div className="w-0.5 h-8 bg-gray-300 rounded-full group-hover:bg-gray-400 transition-colors" />
          </div>

          {/* Chat Panel (Right) */}
          <div
            className="flex-shrink-0 relative h-full bg-white border-l border-gray-200"
            style={{ width: `${chatWidth}px` }}
          >
            <Chat />
          </div>
        </div>
      </div>
    </div>
  );
}
