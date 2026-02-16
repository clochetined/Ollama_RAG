"use client";

import { useState } from "react";
import { ChevronDown, ChevronRight, ExternalLink } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { SourceMeta } from "../types";

interface SourceCardProps {
  source: SourceMeta;
}

export function SourceCard({ source }: SourceCardProps) {
  const [expanded, setExpanded] = useState(false);

  const typeLabel = source.source_type === "jira" ? "Jira" : "Confluence";
  const scorePercent = Math.round(source.score * 100);

  return (
    <Card className="cursor-pointer" onClick={() => setExpanded(!expanded)}>
      <CardHeader className="p-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 min-w-0">
            {expanded ? (
              <ChevronDown className="h-4 w-4 shrink-0 text-slate-500" />
            ) : (
              <ChevronRight className="h-4 w-4 shrink-0 text-slate-500" />
            )}
            <span
              className={`text-xs px-1.5 py-0.5 rounded font-medium ${
                source.source_type === "jira"
                  ? "bg-blue-100 text-blue-700"
                  : "bg-green-100 text-green-700"
              }`}
            >
              {typeLabel}
            </span>
            <CardTitle className="text-sm truncate">{source.title}</CardTitle>
          </div>
          <span className="text-xs text-slate-500 shrink-0 ml-2">
            {scorePercent}%
          </span>
        </div>
      </CardHeader>
      {expanded && (
        <CardContent className="p-3 pt-0">
          <p className="text-xs text-slate-600 mb-2">{source.snippet}</p>
          {source.url && (
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-rakuten-crimson hover:underline inline-flex items-center gap-1"
              onClick={(e) => e.stopPropagation()}
            >
              Open <ExternalLink className="h-3 w-3" />
            </a>
          )}
        </CardContent>
      )}
    </Card>
  );
}
