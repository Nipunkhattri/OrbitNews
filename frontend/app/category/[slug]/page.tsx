"use client";

import { useState, useEffect, useCallback } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowLeft, Loader2 } from "lucide-react";
import { NewsArticle, Category } from "@/types";
import { getFeed, getCategoryBySlug } from "@/services/api";
import { getCategoryColor } from "@/lib/utils";
import ArticleCard from "@/components/news/ArticleCard";
import SkeletonCard from "@/components/news/SkeletonCard";

export default function CategoryPage() {
  const params = useParams();
  const slug = params.slug as string;

  const [articles, setArticles] = useState<NewsArticle[]>([]);
  const [category, setCategory] = useState<Category | undefined>();
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);

  useEffect(() => {
    async function load() {
      setLoading(true);
      setPage(1);
      try {
        const cat = await getCategoryBySlug(slug);
        setCategory(cat);
        const feed = await getFeed(1, 12, cat?.id);
        setArticles(feed.items);
        setHasMore(feed.has_more);
      } catch (err) {
        console.error("Failed to load category:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [slug]);

  const loadMore = useCallback(async () => {
    if (loadingMore || !hasMore) return;
    setLoadingMore(true);
    try {
      const nextPage = page + 1;
      const feed = await getFeed(nextPage, 12, category?.id);
      setArticles((prev) => [...prev, ...feed.items]);
      setPage(nextPage);
      setHasMore(feed.has_more);
    } catch (err) {
      console.error("Failed to load more:", err);
    } finally {
      setLoadingMore(false);
    }
  }, [page, category, loadingMore, hasMore]);

  const accentColor = getCategoryColor(slug);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
      {/* Back */}
      <Link
        href="/"
        className="inline-flex items-center gap-2 text-sm font-medium mb-6 transition-colors hover:underline"
        style={{ color: "var(--text-muted)" }}
      >
        <ArrowLeft className="w-4 h-4" /> Back to Home
      </Link>

      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="mb-8"
      >
        <div className="flex items-center gap-3 mb-2">
          <div className="w-1.5 h-10 rounded-full" style={{ backgroundColor: accentColor }} />
          <h1 className="font-headline text-3xl sm:text-4xl font-bold capitalize" style={{ color: "var(--text-primary)" }}>
            {category?.name || slug}
          </h1>
        </div>
        <p className="text-sm ml-5 pl-1" style={{ color: "var(--text-muted)" }}>
          Latest AI-curated {category?.name || slug} news from verified sources worldwide.
        </p>
      </motion.div>

      {/* Articles */}
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
            <SkeletonCard key={i} />
          ))}
        </div>
      ) : articles.length === 0 ? (
        <div className="text-center py-16">
          <p className="text-lg" style={{ color: "var(--text-muted)" }}>
            No articles found in this category yet.
          </p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {articles.map((article, i) => (
              <ArticleCard key={article.id} article={article} index={i} />
            ))}
          </div>

          {/* Load more */}
          {hasMore && (
            <div className="flex justify-center mt-10">
              <button
                onClick={loadMore}
                disabled={loadingMore}
                className="inline-flex items-center gap-2 px-8 py-3 rounded-xl text-sm font-semibold text-white transition-all hover:scale-[1.02] disabled:opacity-50"
                style={{ backgroundColor: accentColor }}
              >
                {loadingMore ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" /> Loading...
                  </>
                ) : (
                  "Load More Articles"
                )}
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
