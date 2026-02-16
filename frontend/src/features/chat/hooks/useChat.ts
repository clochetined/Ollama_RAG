"use client";

import { useCallback, useRef, useState } from "react";
import { streamChat, type SourceMeta } from "@/lib/api";
import type { Message } from "../types";

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sources, setSources] = useState<SourceMeta[]>([]);
  const controllerRef = useRef<AbortController | null>(null);

  const sendMessage = useCallback(
    (text: string, filters: Record<string, string> | null = null) => {
      if (!text.trim() || isStreaming) return;

      const userMessage: Message = {
        id: crypto.randomUUID(),
        role: "user",
        content: text,
        sources: [],
      };

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: "",
        sources: [],
      };

      setMessages((prev) => [...prev, userMessage, assistantMessage]);
      setIsStreaming(true);
      setSources([]);

      const controller = streamChat(text, sessionId, filters, {
        onToken(token) {
          setMessages((prev) => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last.role === "assistant") {
              updated[updated.length - 1] = {
                ...last,
                content: last.content + token,
              };
            }
            return updated;
          });
        },
        onSources(newSources) {
          setSources(newSources);
          setMessages((prev) => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last.role === "assistant") {
              updated[updated.length - 1] = { ...last, sources: newSources };
            }
            return updated;
          });
        },
        onSessionId(id) {
          setSessionId(id);
        },
        onError(error) {
          setMessages((prev) => {
            const updated = [...prev];
            const last = updated[updated.length - 1];
            if (last.role === "assistant") {
              updated[updated.length - 1] = {
                ...last,
                content: `Error: ${error}`,
              };
            }
            return updated;
          });
          setIsStreaming(false);
        },
        onDone() {
          setIsStreaming(false);
        },
      });

      controllerRef.current = controller;
    },
    [isStreaming, sessionId]
  );

  const stopStreaming = useCallback(() => {
    controllerRef.current?.abort();
    setIsStreaming(false);
  }, []);

  const clearChat = useCallback(() => {
    setMessages([]);
    setSessionId(null);
    setSources([]);
  }, []);

  return {
    messages,
    isStreaming,
    sessionId,
    sources,
    sendMessage,
    stopStreaming,
    clearChat,
    setMessages,
    setSessionId,
  };
}
