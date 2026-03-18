"use client";

import { AlertTriangle } from "lucide-react";
import { NewsArticle } from "@/types";

interface BreakingNewsProps {
  articles: NewsArticle[];
}

export default function BreakingNews({ articles }: BreakingNewsProps) {
  if (articles.length === 0) return null;

  const headlines = articles.slice(0, 6).map((a) => a.title);
  // Duplicate for seamless loop
  const tickerItems = [...headlines, ...headlines];

  return (
    <div className="relative overflow-hidden" style={{ backgroundColor: "var(--accent)" }}>
      <div className="max-w-7xl mx-auto flex items-center">
        {/* Label */}
        <div className="shrink-0 flex items-center gap-2 px-4 py-2.5 font-bold text-xs uppercase tracking-wider text-white bg-black/20 z-10">
          <AlertTriangle className="w-3.5 h-3.5" />
          Breaking
        </div>

        {/* Ticker */}
        <div className="overflow-hidden flex-1">
          <div className="ticker-animate flex whitespace-nowrap">
            {tickerItems.map((headline, i) => (
              <span key={i} className="inline-flex items-center text-sm text-white/95 font-medium mx-8">
                <span className="w-1.5 h-1.5 rounded-full bg-white/60 mr-3 shrink-0" />
                {headline}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
