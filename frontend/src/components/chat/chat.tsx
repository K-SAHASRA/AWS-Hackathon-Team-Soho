"use client";

import { useState, useEffect, useRef } from "react";
import { Send, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { cn } from "@/lib/utils";
import ReactMarkdown from "react-markdown";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
  toolsUsed?: string[];
}

interface ToolActivity {
  tool: string;
  status: "calling" | "completed";
  timestamp: Date;
}

export function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [toolActivity, setToolActivity] = useState<ToolActivity[]>([]);
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  const toolNameMap: { [key: string]: string } = {
    "/current-status": "📊 Get Current Posture Status",
    "/history": "📅 Get Posture History",
    "/recommendations": "💡 Get Personalized Recommendations",
  };

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Initialize with welcome message
  useEffect(() => {
    setMessages([
      {
        id: "welcome",
        role: "assistant",
        content:
          "Hello! I'm your Posture Coach. I can help you maintain healthy sitting posture and overall wellness. Feel free to ask me anything about posture, or share your sensor data for analysis!",
        timestamp: new Date(),
      },
    ]);
  }, []);

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input.trim(),
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);
    setToolActivity([]);

    // Show "thinking" state
    setTimeout(() => {
      if (isLoading) {
        setToolActivity([
          {
            tool: "🤔 Analyzing your question...",
            status: "calling",
            timestamp: new Date(),
          },
        ]);
      }
    }, 500);

    try {
      const response = await fetch(`${API_URL}/api/v1/agents/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: userMessage.content,
          session_id: sessionId,
          agent_name: "PostureCoachAgent",
          enable_trace: true, // Enable trace to get tool info
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Store session ID for subsequent messages
      if (data.session_id && !sessionId) {
        setSessionId(data.session_id);
      }

      // Extract tool usage from trace if available
      const toolsUsed: string[] = [];
      if (data.trace) {
        // Parse trace to find tool invocations
        const traceStr = JSON.stringify(data.trace);
        if (traceStr.includes("/current-status")) {
          toolsUsed.push("📊 Fetched Current Posture Status");
        }
        if (traceStr.includes("/history")) {
          toolsUsed.push("📅 Retrieved Posture History");
        }
        if (traceStr.includes("/recommendations")) {
          toolsUsed.push("💡 Generated Recommendations");
        }
      }

      // Update tool activity to show what was used
      if (toolsUsed.length > 0) {
        setToolActivity(
          toolsUsed.map((tool) => ({
            tool,
            status: "completed" as const,
            timestamp: new Date(),
          }))
        );
        // Keep tool activity visible briefly
        setTimeout(() => setToolActivity([]), 3000);
      }

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: data.response,
        timestamp: new Date(),
        toolsUsed: toolsUsed.length > 0 ? toolsUsed : undefined,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error("Error sending message:", error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content:
          "I'm sorry, I'm having trouble connecting to the backend. Please make sure the server is running on port 8000.",
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="flex flex-col h-full bg-[#fdfaf4]">
      {/* Messages Area */}
      <ScrollArea className="flex-1 px-4 py-4" ref={scrollAreaRef}>
        <div className="space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={cn(
                "flex gap-3",
                message.role === "user" ? "justify-end" : "justify-start"
              )}
            >
              <div
                className={cn(
                  "max-w-[75%] rounded-lg px-3 py-2 shadow-sm",
                  message.role === "user"
                    ? "bg-[#2d9d9b] text-white"
                    : "bg-white border border-gray-200 text-[#0f1d1d]"
                )}
              >
                {/* Tool Usage Badge for assistant messages */}
                {message.role === "assistant" && message.toolsUsed && message.toolsUsed.length > 0 && (
                  <div className="mb-2 flex flex-wrap gap-1">
                    {message.toolsUsed.map((tool, idx) => (
                      <span
                        key={idx}
                        className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800 border border-green-200"
                      >
                        {tool}
                      </span>
                    ))}
                  </div>
                )}
                <div className="text-sm leading-relaxed prose prose-sm max-w-none dark:prose-invert">
                  <ReactMarkdown
                    components={{
                      // Style headings
                      h1: ({ node, ...props }) => (
                        <h1 className="text-lg font-bold mt-4 mb-2 text-[#0f1d1d]" {...props} />
                      ),
                      h2: ({ node, ...props }) => (
                        <h2 className="text-base font-semibold mt-3 mb-2 text-[#0f1d1d]" {...props} />
                      ),
                      h3: ({ node, ...props }) => (
                        <h3 className="text-sm font-medium mt-2 mb-1 text-[#0f1d1d]" {...props} />
                      ),
                      // Style lists
                      ul: ({ node, ...props }) => (
                        <ul className="list-disc pl-5 my-2 space-y-1" {...props} />
                      ),
                      ol: ({ node, ...props }) => (
                        <ol className="list-decimal pl-5 my-2 space-y-1" {...props} />
                      ),
                      li: ({ node, ...props }) => (
                        <li className="text-sm" {...props} />
                      ),
                      // Style paragraphs
                      p: ({ node, ...props }) => (
                        <p className="my-2" {...props} />
                      ),
                      // Style strong/bold
                      strong: ({ node, ...props }) => (
                        <strong className="font-semibold text-[#0f1d1d]" {...props} />
                      ),
                      // Style code
                      code: ({ node, ...props }) => (
                        <code className="bg-gray-100 px-1 py-0.5 rounded text-sm" {...props} />
                      ),
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                </div>
                <p
                  className={cn(
                    "text-xs mt-1.5",
                    message.role === "user" ? "text-[#8fc9c8]" : "text-gray-400"
                  )}
                >
                  {message.timestamp.toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </p>
              </div>
              {message.role === "user" && (
                <Avatar className="h-7 w-7 mt-1 flex-shrink-0">
                  <AvatarFallback className="bg-[#dfd8cf]">
                    <User className="w-4 h-4 text-[#0f1d1d]" />
                  </AvatarFallback>
                </Avatar>
              )}
            </div>
          ))}
          {isLoading && (
            <div className="flex flex-col gap-2 justify-start">
              {/* Tool Activity Indicators */}
              {toolActivity.length > 0 && (
                <div className="max-w-[75%] rounded-lg px-3 py-2 bg-blue-50 border border-blue-200 shadow-sm">
                  <div className="space-y-2">
                    {toolActivity.map((activity, idx) => (
                      <div key={idx} className="flex items-center gap-2 text-sm">
                        {activity.status === "calling" ? (
                          <div className="flex gap-1">
                            <div className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse" />
                            <div
                              className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse"
                              style={{ animationDelay: "0.2s" }}
                            />
                            <div
                              className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse"
                              style={{ animationDelay: "0.4s" }}
                            />
                          </div>
                        ) : (
                          <span className="text-green-600">✓</span>
                        )}
                        <span className="text-blue-800 font-medium">
                          {activity.tool}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              
              {/* Typing Indicator */}
              <div className="max-w-[75%] rounded-lg px-3 py-2 bg-white border border-gray-200 shadow-sm">
                <div className="flex gap-1">
                  <div className="w-2 h-2 rounded-full bg-[#2d9d9b] animate-bounce" />
                  <div
                    className="w-2 h-2 rounded-full bg-[#2d9d9b] animate-bounce"
                    style={{ animationDelay: "0.2s" }}
                  />
                  <div
                    className="w-2 h-2 rounded-full bg-[#2d9d9b] animate-bounce"
                    style={{ animationDelay: "0.4s" }}
                  />
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>

      {/* Input Area */}
      <div className="border-t border-gray-200 bg-white px-4 py-4">
        <div className="relative mb-2">
          <Textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyPress}
            placeholder="Ask about your posture or share sensor data..."
            disabled={isLoading}
            className="min-h-[52px] max-h-[200px] pr-12 resize-none transition-all text-sm border-gray-300 focus-visible:ring-[#2d9d9b]"
          />
          <Button
            onClick={sendMessage}
            disabled={isLoading || !input.trim()}
            size="sm"
            className="absolute right-2 bottom-2 h-8 w-8 p-0 bg-[#2d9d9b] hover:bg-[#205d5b] text-white"
          >
            <Send className="h-4 w-4 text-white" />
          </Button>
        </div>
      </div>
    </div>
  );
}
