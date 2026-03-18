"use client";

import Link from "next/link";
import Image from "next/image";
import { motion } from "framer-motion";
import { Clock, ExternalLink } from "lucide-react";
import { NewsArticle } from "@/types";
import { resolveImageUrl, timeAgo, truncate, getCategoryColor } from "@/lib/utils";

interface ArticleCardProps {
  article: NewsArticle;
  index?: number;
  variant?: "default" | "horizontal" | "compact";
}

export default function ArticleCard({ article, index = 0, variant = "default" }: ArticleCardProps) {
  const categoryColor = article.category ? getCategoryColor(article.category.slug) : "#6b7280";

  if (variant === "horizontal") {
    return (
      <motion.article
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: index * 0.05, duration: 0.4 }}
        className="article-card group"
      >
        <Link href={`/article/${article.id}`} className="flex gap-4">
          <div className="relative w-32 h-24 sm:w-40 sm:h-28 rounded-lg overflow-hidden shrink-0">
            <Image
              src={resolveImageUrl(article.image_url)}
              alt={article.title}
              fill
              className="object-cover transition-transform duration-500 group-hover:scale-105"
              sizes="160px"
            />
          </div>
          <div className="flex flex-col justify-center min-w-0">
            {article.category && (
              <span
                className="category-chip mb-2 self-start"
                style={{ backgroundColor: categoryColor, color: "#fff" }}
              >
                {article.category.name}
              </span>
            )}
            <h3
              className="font-headline text-sm sm:text-base font-bold leading-snug line-clamp-2 group-hover:underline decoration-1 underline-offset-2"
              style={{ color: "var(--text-primary)" }}
            >
              {article.title}
            </h3>
            <div className="flex items-center gap-3 mt-2 text-xs" style={{ color: "var(--text-muted)" }}>
              <span className="flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {timeAgo(article.created_at)}
              </span>
            </div>
          </div>
        </Link>
      </motion.article>
    );
  }

  if (variant === "compact") {
    return (
      <motion.article
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: index * 0.05, duration: 0.3 }}
      >
        <Link href={`/article/${article.id}`} className="group flex items-start gap-3 py-3">
          <span className="text-2xl font-headline font-bold shrink-0 w-8" style={{ color: "var(--border)" }}>
            {String(index + 1).padStart(2, "0")}
          </span>
          <div>
            <h4
              className="text-sm font-semibold leading-snug line-clamp-2 group-hover:underline decoration-1 underline-offset-2"
              style={{ color: "var(--text-primary)" }}
            >
              {article.title}
            </h4>
            <span className="text-xs mt-1 block" style={{ color: "var(--text-muted)" }}>
              {timeAgo(article.created_at)}
            </span>
          </div>
        </Link>
      </motion.article>
    );
  }

  // Default card
  return (
    <motion.article
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05, duration: 0.4 }}
      className="article-card group rounded-xl overflow-hidden"
      style={{ backgroundColor: "var(--bg-secondary)", boxShadow: "var(--card-shadow)" }}
    >
      <Link href={`/article/${article.id}`}>
        {/* Image */}
        <div className="relative w-full aspect-[16/10] overflow-hidden">
          <Image
            src={resolveImageUrl(article.image_url)}
            alt={article.title}
            fill
            className="object-cover transition-transform duration-500 group-hover:scale-105"
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
          />
          {article.category && (
            <span
              className="absolute top-3 left-3 category-chip"
              style={{ backgroundColor: categoryColor, color: "#fff" }}
            >
              {article.category.name}
            </span>
          )}
        </div>

        {/* Content */}
        <div className="p-4 sm:p-5">
          <h3
            className="font-headline text-lg font-bold leading-snug line-clamp-2 group-hover:underline decoration-1 underline-offset-2"
            style={{ color: "var(--text-primary)" }}
          >
            {article.title}
          </h3>
          <p className="mt-2 text-sm leading-relaxed line-clamp-2" style={{ color: "var(--text-secondary)" }}>
            {truncate(article.summary, 120)}
          </p>

          {/* Meta */}
          <div className="flex items-center justify-between mt-4 pt-3 border-t" style={{ borderColor: "var(--border)" }}>
            <div className="flex items-center gap-3 text-xs" style={{ color: "var(--text-muted)" }}>
              <span className="flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {timeAgo(article.created_at)}
              </span>
            </div>
            {article.category && (
              <span className="flex items-center gap-1 text-xs font-medium" style={{ color: "var(--accent)" }}>
                <ExternalLink className="w-3 h-3" />
                {article.category.name}
              </span>
            )}
          </div>
        </div>
      </Link>
    </motion.article>
  );
}
