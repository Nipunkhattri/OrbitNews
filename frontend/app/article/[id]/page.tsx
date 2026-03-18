"use client";

import { useState, useEffect } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import Image from "next/image";
import { motion } from "framer-motion";
import {
  ArrowLeft,
  Clock,
  Eye,
  ExternalLink,
  Share2,
  Bookmark,
  ThumbsUp,
} from "lucide-react";
import { NewsDetail, NewsArticle } from "@/types";
import { getArticleDetail, getTrending, getSourceDisplayName } from "@/services/api";
import { resolveImageUrl, formatDate, timeAgo, getCategoryColor } from "@/lib/utils";
import ArticleCard from "@/components/news/ArticleCard";
import SkeletonCard from "@/components/news/SkeletonCard";

export default function ArticlePage() {
  const params = useParams();
  const [article, setArticle] = useState<NewsDetail | null>(null);
  const [related, setRelated] = useState<NewsArticle[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const id = Number(params.id);
        const [detail, trending] = await Promise.all([
          getArticleDetail(id),
          getTrending(),
        ]);
        setArticle(detail);
        setRelated(trending.filter((a) => a.id !== id).slice(0, 3));
      } catch (err) {
        console.error("Failed to load article:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [params.id]);

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <div className="skeleton h-8 w-48 mb-6" />
        <div className="skeleton w-full aspect-[16/8] rounded-xl mb-8" />
        <div className="space-y-4">
          <div className="skeleton h-10 w-full" />
          <div className="skeleton h-10 w-3/4" />
          <div className="skeleton h-4 w-32" />
          <div className="space-y-3 mt-8">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="skeleton h-4 w-full" />
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (!article) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 py-16 text-center">
        <h1 className="font-headline text-3xl font-bold mb-4" style={{ color: "var(--text-primary)" }}>
          Article Not Found
        </h1>
        <p className="mb-8" style={{ color: "var(--text-muted)" }}>
          The article you&apos;re looking for doesn&apos;t exist or has been removed.
        </p>
        <Link
          href="/"
          className="inline-flex items-center gap-2 px-6 py-3 rounded-lg text-white font-medium"
          style={{ backgroundColor: "var(--accent)" }}
        >
          <ArrowLeft className="w-4 h-4" /> Back to Home
        </Link>
      </div>
    );
  }

  const catColor = article.category ? getCategoryColor(article.category.slug) : "#6b7280";

  return (
    <div>
      {/* Back nav */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4">
        <Link
          href="/"
          className="inline-flex items-center gap-2 text-sm font-medium transition-colors hover:underline"
          style={{ color: "var(--text-muted)" }}
        >
          <ArrowLeft className="w-4 h-4" /> Back to Home
        </Link>
      </div>

      {/* Hero image */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.5 }}
        className="max-w-5xl mx-auto px-4 sm:px-6"
      >
        <div className="relative w-full aspect-[21/9] max-h-[400px] rounded-2xl overflow-hidden">
          <Image
            src={resolveImageUrl(article.image_url)}
            alt={article.title}
            fill
            className="object-cover"
            sizes="100vw"
            priority
          />
        </div>
      </motion.div>

      {/* Article content */}
      <motion.article
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2, duration: 0.5 }}
        className="max-w-5xl mx-auto px-4 sm:px-6 py-8"
      >
        {/* Category & date */}
        <div className="flex items-center gap-3 mb-4">
          {article.category && (
            <Link href={`/category/${article.category.slug}`}>
              <span
                className="category-chip"
                style={{ backgroundColor: catColor, color: "#fff" }}
              >
                {article.category.name}
              </span>
            </Link>
          )}
          <span className="text-xs" style={{ color: "var(--text-muted)" }}>
            {formatDate(article.created_at)}
          </span>
        </div>

        {/* Title */}
        <h1
          className="font-headline text-3xl sm:text-4xl lg:text-5xl font-bold leading-tight mb-6"
          style={{ color: "var(--text-primary)" }}
        >
          {article.title}
        </h1>

        {/* Meta bar */}
        <div
          className="flex flex-wrap items-center gap-4 pb-6 mb-8 border-b"
          style={{ borderColor: "var(--border)" }}
        >
          <div className="flex items-center gap-4 text-sm" style={{ color: "var(--text-muted)" }}>
            <span className="flex items-center gap-1">
              <Clock className="w-4 h-4" />
              {timeAgo(article.created_at)}
            </span>
            <span className="flex items-center gap-1">
              <Eye className="w-4 h-4" />
              {article.view_count.toLocaleString()} views
            </span>
            <span className="flex items-center gap-1">
              <ThumbsUp className="w-4 h-4" />
              {article.like_count.toLocaleString()} likes
            </span>
          </div>
          <div className="flex items-center gap-2 ml-auto">
            <button
              className="p-2 rounded-lg transition-colors hover:bg-[var(--bg-tertiary)]"
              style={{ color: "var(--text-muted)" }}
              aria-label="Share"
            >
              <Share2 className="w-4 h-4" />
            </button>
            <button
              className="p-2 rounded-lg transition-colors hover:bg-[var(--bg-tertiary)]"
              style={{ color: "var(--text-muted)" }}
              aria-label="Save"
            >
              <Bookmark className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Article body */}
        <div
          className="prose prose-lg max-w-none text-base sm:text-lg leading-relaxed"
          style={{ color: "var(--text-secondary)" }}
        >
          {article.summary.split("\n").map((paragraph, i) => (
            <p key={i} className="mb-4">
              {paragraph}
            </p>
          ))}
        </div>

        {/* Sources */}
        {article.sources && article.sources.length > 0 && (
          <div className="mt-10 pt-6 border-t" style={{ borderColor: "var(--border)" }}>
            <h3 className="text-sm font-bold uppercase tracking-wider mb-4" style={{ color: "var(--text-muted)" }}>
              Sources
            </h3>
            <div className="flex flex-wrap gap-3">
              {article.sources.map((sourceUrl, i) => (
                <a
                  key={i}
                  href={sourceUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all hover:scale-[1.02]"
                  style={{
                    backgroundColor: "var(--bg-tertiary)",
                    color: "var(--text-primary)",
                    border: "1px solid var(--border)",
                  }}
                >
                  <ExternalLink className="w-3.5 h-3.5" style={{ color: "var(--accent)" }} />
                  {getSourceDisplayName(sourceUrl)}
                </a>
              ))}
            </div>
          </div>
        )}

        {/* AI disclaimer */}
        <div
          className="mt-8 p-4 rounded-xl text-xs leading-relaxed"
          style={{
            backgroundColor: "var(--bg-tertiary)",
            color: "var(--text-muted)",
            border: "1px solid var(--border)",
          }}
        >
          This article was generated by AI agents that research, fact-check, and write news stories from multiple
          verified sources. Always refer to the original sources for the most accurate information.
        </div>
      </motion.article>

      {/* Related articles */}
      {related.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 pb-12">
          <hr className="news-divider-thick" />
          <h2 className="font-headline text-2xl font-bold mb-6" style={{ color: "var(--text-primary)" }}>
            More Stories
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {related.map((a, i) => (
              <ArticleCard key={a.id} article={a} index={i} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
