"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { CheckCircle2, AlertCircle, ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { fetchStatus } from "@/lib/api";

export default function SetupPage() {
  const router = useRouter();
  const [baseUrl, setBaseUrl] = useState("");
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [status, setStatus] = useState<{
    ollama: boolean;
    qdrant: boolean;
  } | null>(null);
  const [checking, setChecking] = useState(false);

  const checkConnection = async () => {
    setChecking(true);
    try {
      const data = await fetchStatus();
      setStatus({
        ollama: data.ollama?.available ?? false,
        qdrant: data.qdrant?.available ?? false,
      });
    } catch {
      setStatus({ ollama: false, qdrant: false });
    }
    setChecking(false);
  };

  const StatusIcon = ({ ok }: { ok: boolean }) =>
    ok ? (
      <CheckCircle2 className="h-5 w-5 text-green-500" />
    ) : (
      <AlertCircle className="h-5 w-5 text-red-500" />
    );

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="w-full max-w-lg space-y-6">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-slate-900">Setup</h1>
          <p className="text-sm text-slate-500 mt-1">
            サービス接続を設定してください
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Atlassian Credentials</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Input
              placeholder="Base URL (e.g., https://your-domain.atlassian.net)"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
            />
            <Input
              placeholder="Email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <Input
              placeholder="API Token"
              type="password"
              value={token}
              onChange={(e) => setToken(e.target.value)}
            />
            <p className="text-xs text-slate-400">
              Set these in backend/.env to persist
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Service Status</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button
              onClick={checkConnection}
              variant="secondary"
              className="w-full"
              disabled={checking}
            >
              {checking ? "Checking..." : "Check Connection"}
            </Button>
            {status && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm">Ollama</span>
                  <StatusIcon ok={status.ollama} />
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Qdrant</span>
                  <StatusIcon ok={status.qdrant} />
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        <Button onClick={() => router.push("/chat")} className="w-full">
          Go to Chat <ArrowRight className="h-4 w-4 ml-2" />
        </Button>
      </div>
    </div>
  );
}
