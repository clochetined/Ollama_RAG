export interface SourceMeta {
  title: string;
  url: string;
  source_type: string;
  score: number;
  snippet: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources: SourceMeta[];
}

export interface Session {
  id: string;
  title: string;
  created_at: string;
}
