"use client";

import { useRef } from "react";
import { ChevronLeft, ChevronRight, TrendingUp } from "lucide-react";
import { Category } from "@/types";
import CategoryChip from "@/components/ui/CategoryChip";

interface TrendingBarProps {
  categories: Category[];
  activeSlug?: string;
  onCategoryClick?: (slug: string) => void;
}

export default function TrendingBar({ categories, activeSlug, onCategoryClick }: TrendingBarProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  const scroll = (dir: "left" | "right") => {
    if (!scrollRef.current) return;
    const amount = 200;
    scrollRef.current.scrollBy({
      left: dir === "left" ? -amount : amount,
      behavior: "smooth",
    });
  };

  return (
    <div className="border-y py-3" style={{ borderColor: "var(--border)", backgroundColor: "var(--bg-secondary)" }}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="flex items-center gap-4">
          {/* Label */}
          <div className="flex items-center gap-2 shrink-0">
            <TrendingUp className="w-4 h-4" style={{ color: "var(--accent)" }} />
            <span className="text-xs font-bold uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>
              Trending
            </span>
          </div>

          {/* Scroll buttons */}
          <button
            onClick={() => scroll("left")}
            className="hidden sm:flex p-1 rounded shrink-0 hover:bg-[var(--bg-tertiary)]"
            style={{ color: "var(--text-muted)" }}
          >
            <ChevronLeft className="w-4 h-4" />
          </button>

          {/* Category chips */}
          <div ref={scrollRef} className="flex-1 flex gap-2 overflow-x-auto hide-scrollbar">
            {onCategoryClick && (
              <CategoryChip
                name="All"
                slug="all"
                active={!activeSlug || activeSlug === "all"}
                onClick={() => onCategoryClick("all")}
              />
            )}
            {categories.map((cat) => (
              <CategoryChip
                key={cat.id}
                name={cat.name}
                slug={cat.slug}
                active={activeSlug === cat.slug}
                onClick={onCategoryClick ? () => onCategoryClick(cat.slug) : undefined}
              />
            ))}
          </div>

          <button
            onClick={() => scroll("right")}
            className="hidden sm:flex p-1 rounded shrink-0 hover:bg-[var(--bg-tertiary)]"
            style={{ color: "var(--text-muted)" }}
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
