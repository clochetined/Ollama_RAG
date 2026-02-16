"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { ingestJira, ingestConfluence } from "@/lib/api";

interface SettingsModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function SettingsModal({ open, onOpenChange }: SettingsModalProps) {
  const [jql, setJql] = useState("project = PROJ ORDER BY updated DESC");
  const [spaceKey, setSpaceKey] = useState("");
  const [ingesting, setIngesting] = useState(false);
  const [result, setResult] = useState<string | null>(null);

  const handleIngestJira = async () => {
    if (!jql.trim()) return;
    setIngesting(true);
    setResult(null);
    try {
      const data = await ingestJira(jql);
      setResult(`Jira: ${data.documents_indexed} documents indexed`);
    } catch (e: any) {
      setResult(`Error: ${e.message}`);
    }
    setIngesting(false);
  };

  const handleIngestConfluence = async () => {
    if (!spaceKey.trim()) return;
    setIngesting(true);
    setResult(null);
    try {
      const data = await ingestConfluence(spaceKey);
      setResult(`Confluence: ${data.documents_indexed} documents indexed`);
    } catch (e: any) {
      setResult(`Error: ${e.message}`);
    }
    setIngesting(false);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Settings & Data Ingestion</DialogTitle>
        </DialogHeader>

        <div className="space-y-6 mt-4">
          {/* Jira Ingestion */}
          <div className="space-y-2">
            <label className="text-sm font-medium text-slate-700">
              Jira JQL Query
            </label>
            <Input
              value={jql}
              onChange={(e) => setJql(e.target.value)}
              placeholder="project = PROJ ORDER BY updated DESC"
            />
            <Button
              onClick={handleIngestJira}
              variant="secondary"
              size="sm"
              disabled={ingesting}
            >
              {ingesting ? "Ingesting..." : "Ingest Jira Issues"}
            </Button>
          </div>

          {/* Confluence Ingestion */}
          <div className="space-y-2">
            <label className="text-sm font-medium text-slate-700">
              Confluence Space Key
            </label>
            <Input
              value={spaceKey}
              onChange={(e) => setSpaceKey(e.target.value)}
              placeholder="TEAM"
            />
            <Button
              onClick={handleIngestConfluence}
              variant="secondary"
              size="sm"
              disabled={ingesting}
            >
              {ingesting ? "Ingesting..." : "Ingest Confluence Pages"}
            </Button>
          </div>

          {/* Result */}
          {result && (
            <p
              className={`text-sm ${
                result.startsWith("Error")
                  ? "text-red-600"
                  : "text-green-600"
              }`}
            >
              {result}
            </p>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}
