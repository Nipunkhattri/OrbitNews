"use client";

import Link from "next/link";
import Image from "next/image";
import { Clock } from "lucide-react";
import { NewsArticle } from "@/types";
import { resolveImageUrl, timeAgo, getCategoryColor } from "@/lib/utils";

interface ArticleCardSmallProps {
  article: NewsArticle;
}

export default function ArticleCardSmall({ article }: ArticleCardSmallProps) {
  const categoryColor = article.category ? getCategoryColor(article.category.slug) : "#6b7280";

  return (
    <Link href={`/article/${article.id}`} className="group flex gap-3 py-3">
      <div className="relative w-20 h-20 rounded-lg overflow-hidden shrink-0">
        <Image
          src={resolveImageUrl(article.image_url)}
          alt={article.title}
          fill
          className="object-cover transition-transform duration-500 group-hover:scale-105"
          sizes="80px"
        />
      </div>
      <div className="flex flex-col justify-center min-w-0">
        {article.category && (
          <span
            className="category-chip mb-1 self-start"
            style={{ backgroundColor: categoryColor, color: "#fff" }}
          >
            {article.category.name}
          </span>
        )}
        <h4
          className="text-sm font-semibold leading-snug line-clamp-2 group-hover:underline decoration-1 underline-offset-2"
          style={{ color: "var(--text-primary)" }}
        >
          {article.title}
        </h4>
        <span className="flex items-center gap-1 text-xs mt-1" style={{ color: "var(--text-muted)" }}>
          <Clock className="w-3 h-3" />
          {timeAgo(article.created_at)}
        </span>
      </div>
    </Link>
  );
}
