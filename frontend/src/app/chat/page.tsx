"use client";

import { useEffect, useState } from "react";
import { MessageSquarePlus, Settings, Database } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { ChatInput } from "@/features/chat/components/ChatInput";
import { MessageList } from "@/features/chat/components/MessageList";
import { SourceCard } from "@/features/chat/components/SourceCard";
import { useChat } from "@/features/chat/hooks/useChat";
import { SettingsModal } from "@/features/settings/components/SettingsModal";
import { fetchSessions, fetchSessionMessages, type SourceMeta } from "@/lib/api";
import type { Session } from "@/features/chat/types";

export default function ChatPage() {
  const {
    messages,
    isStreaming,
    sources,
    sendMessage,
    stopStreaming,
    clearChat,
    setMessages,
    setSessionId,
  } = useChat();

  const [sessions, setSessions] = useState<Session[]>([]);
  const [settingsOpen, setSettingsOpen] = useState(false);

  useEffect(() => {
    fetchSessions()
      .then((data) => setSessions(data.sessions || []))
      .catch(() => {});
  }, []);

  const loadSession = async (session: Session) => {
    try {
      const data = await fetchSessionMessages(session.id);
      setSessionId(session.id);
      setMessages(
        (data.messages || []).map((m: any) => ({
          id: m.id,
          role: m.role,
          content: m.content,
          sources: m.sources || [],
        }))
      );
    } catch {
      /* ignore */
    }
  };

  return (
    <div className="flex h-screen">
      {/* Left sidebar - Session history */}
      <div className="w-64 border-r border-slate-200 bg-white flex flex-col">
        <div className="p-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="font-semibold text-sm text-slate-700">History</h2>
          <Button variant="ghost" size="icon" onClick={clearChat}>
            <MessageSquarePlus className="h-4 w-4" />
          </Button>
        </div>
        <ScrollArea className="flex-1">
          <div className="p-2 space-y-1">
            {sessions.map((session) => (
              <button
                key={session.id}
                onClick={() => loadSession(session)}
                className="w-full text-left px-3 py-2 text-sm rounded-md hover:bg-slate-100 truncate text-slate-600"
              >
                {session.title || "New Chat"}
              </button>
            ))}
          </div>
        </ScrollArea>
        <div className="p-2 border-t border-slate-200">
          <Button
            variant="ghost"
            size="sm"
            className="w-full justify-start"
            onClick={() => setSettingsOpen(true)}
          >
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </div>
      </div>

      {/* Center - Chat area */}
      <div className="flex-1 flex flex-col">
        <div className="h-12 border-b border-slate-200 bg-white flex items-center px-4">
          <Database className="h-4 w-4 text-rakuten-crimson mr-2" />
          <span className="font-semibold text-sm">Ollama RAG</span>
        </div>
        <MessageList messages={messages} isStreaming={isStreaming} />
        <ChatInput
          onSend={sendMessage}
          onStop={stopStreaming}
          isStreaming={isStreaming}
        />
      </div>

      {/* Right sidebar - Sources */}
      <div className="w-72 border-l border-slate-200 bg-white flex flex-col">
        <div className="p-4 border-b border-slate-200">
          <h2 className="font-semibold text-sm text-slate-700">Sources</h2>
        </div>
        <ScrollArea className="flex-1 p-3">
          <div className="space-y-2">
            {sources.length > 0 ? (
              sources.map((source, i) => (
                <SourceCard key={i} source={source} />
              ))
            ) : (
              <p className="text-xs text-slate-400 text-center mt-4">
                質問すると参照元が表示されます
              </p>
            )}
          </div>
        </ScrollArea>
      </div>

      <SettingsModal open={settingsOpen} onOpenChange={setSettingsOpen} />
    </div>
  );
}
