"use client";

import Link from "next/link";
import { getCategoryColor } from "@/lib/utils";

interface CategoryChipProps {
  name: string;
  slug: string;
  active?: boolean;
  onClick?: () => void;
}

export default function CategoryChip({ name, slug, active, onClick }: CategoryChipProps) {
  const color = getCategoryColor(slug);

  if (onClick) {
    return (
      <button
        onClick={onClick}
        className="category-chip whitespace-nowrap transition-all"
        style={{
          backgroundColor: active ? color : "transparent",
          color: active ? "#ffffff" : color,
          border: `1.5px solid ${color}`,
        }}
      >
        {name}
      </button>
    );
  }

  return (
    <Link
      href={`/category/${slug}`}
      className="category-chip whitespace-nowrap transition-all hover:opacity-80"
      style={{
        backgroundColor: color,
        color: "#ffffff",
      }}
    >
      {name}
    </Link>
  );
}
