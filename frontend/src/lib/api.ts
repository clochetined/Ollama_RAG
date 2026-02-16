const API_BASE = "/api";

export async function fetchStatus() {
  const res = await fetch(`${API_BASE}/status`);
  if (!res.ok) throw new Error("Failed to fetch status");
  return res.json();
}

export async function ingestJira(jql: string, maxResults: number = 50) {
  const res = await fetch(`${API_BASE}/ingest/jira`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ jql, max_results: maxResults }),
  });
  if (!res.ok) throw new Error("Failed to ingest Jira issues");
  return res.json();
}

export async function ingestConfluence(spaceKey: string, limit: number = 50) {
  const res = await fetch(`${API_BASE}/ingest/confluence`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ space_key: spaceKey, limit }),
  });
  if (!res.ok) throw new Error("Failed to ingest Confluence pages");
  return res.json();
}

export async function fetchSessions() {
  const res = await fetch(`${API_BASE}/sessions`);
  if (!res.ok) throw new Error("Failed to fetch sessions");
  return res.json();
}

export async function fetchSessionMessages(sessionId: string) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/messages`);
  if (!res.ok) throw new Error("Failed to fetch messages");
  return res.json();
}

export interface ChatSSECallbacks {
  onToken: (token: string) => void;
  onSources: (sources: SourceMeta[]) => void;
  onSessionId: (sessionId: string) => void;
  onError: (error: string) => void;
  onDone: () => void;
}

export interface SourceMeta {
  title: string;
  url: string;
  source_type: string;
  score: number;
  snippet: string;
}

export function streamChat(
  message: string,
  sessionId: string | null,
  filters: Record<string, string> | null,
  callbacks: ChatSSECallbacks,
): AbortController {
  const controller = new AbortController();

  fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      session_id: sessionId,
      filters,
    }),
    signal: controller.signal,
  })
    .then((res) => {
      if (!res.ok) throw new Error("Chat request failed");
      const reader = res.body?.getReader();
      if (!reader) throw new Error("No response body");

      const decoder = new TextDecoder();
      let buffer = "";

      function processBuffer() {
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (line.startsWith("event: ")) {
            const eventType = line.slice(7).trim();
            // next line should be data
            continue;
          }
          if (line.startsWith("data: ")) {
            const data = line.slice(6);
            // We need to look at the previous event type
            // SSE parsing: look for event/data pairs
          }
        }
      }

      // Better SSE parser
      function processSSE(text: string) {
        buffer += text;
        const events = buffer.split("\n\n");
        buffer = events.pop() || "";

        for (const block of events) {
          if (!block.trim()) continue;
          const lines = block.split("\n");
          let eventType = "";
          let data = "";

          for (const line of lines) {
            if (line.startsWith("event:")) {
              eventType = line.slice(6).trim();
            } else if (line.startsWith("data:")) {
              data = line.slice(5).trim();
            }
          }

          if (eventType === "token") {
            callbacks.onToken(data);
          } else if (eventType === "sources") {
            try {
              callbacks.onSources(JSON.parse(data));
            } catch {
              /* ignore parse error */
            }
          } else if (eventType === "session_id") {
            callbacks.onSessionId(data);
          } else if (eventType === "error") {
            callbacks.onError(data);
          }
        }
      }

      function pump(): Promise<void> {
        return reader!.read().then(({ done, value }) => {
          if (done) {
            if (buffer.trim()) processSSE("\n\n");
            callbacks.onDone();
            return;
          }
          processSSE(decoder.decode(value, { stream: true }));
          return pump();
        });
      }

      return pump();
    })
    .catch((err) => {
      if (err.name !== "AbortError") {
        callbacks.onError(err.message);
      }
    });

  return controller;
}
