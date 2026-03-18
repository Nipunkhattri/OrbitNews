"use client";

import { useState, useEffect, useMemo } from "react";
import { motion } from "framer-motion";
import { Zap, Newspaper } from "lucide-react";
import { NewsArticle, Category } from "@/types";
import { getFeed, getCategories, getTrending } from "@/services/api";
import BreakingNews from "@/components/home/BreakingNews";
import HeroSection from "@/components/home/HeroSection";
import TrendingBar from "@/components/home/TrendingBar";
import CategorySection from "@/components/home/CategorySection";
import ArticleCard from "@/components/news/ArticleCard";
import SkeletonCard from "@/components/news/SkeletonCard";

export default function HomePage() {
  const [articles, setArticles] = useState<NewsArticle[]>([]);
  const [trending, setTrending] = useState<NewsArticle[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeCategory, setActiveCategory] = useState("all");

  useEffect(() => {
    async function load() {
      try {
        const [feedRes, trendingRes, catsRes] = await Promise.all([
          getFeed(1, 50),
          getTrending(),
          getCategories(),
        ]);
        setArticles(feedRes.items);
        setTrending(trendingRes);
        setCategories(catsRes);
      } catch (err) {
        console.error("Failed to load data:", err);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  // Group articles by category
  const articlesByCategory = useMemo(() => {
    const map: Record<string, NewsArticle[]> = {};
    articles.forEach((a) => {
      if (a.category) {
        const slug = a.category.slug;
        if (!map[slug]) map[slug] = [];
        map[slug].push(a);
      }
    });
    return map;
  }, [articles]);

  // Filtered articles for "Latest" section
  const filteredArticles = useMemo(() => {
    if (activeCategory === "all") return articles;
    return articles.filter((a) => a.category?.slug === activeCategory);
  }, [articles, activeCategory]);

  // Hero articles (top 3 trending)
  const heroArticles = trending.slice(0, 3);

  // Breaking news: latest articles sorted by published date (newest first)
  const latestArticles = useMemo(() => {
    return [...articles].sort(
      (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    );
  }, [articles]);

  if (loading) {
    return (
      <div>
        {/* Skeleton hero */}
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
          <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
            <div className="lg:col-span-3 skeleton aspect-[16/10] rounded-2xl" />
            <div className="lg:col-span-2 flex flex-col gap-6">
              <div className="flex-1 skeleton rounded-xl min-h-[200px]" />
              <div className="flex-1 skeleton rounded-xl min-h-[200px]" />
            </div>
          </div>
        </div>
        {/* Skeleton grid */}
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {[...Array(6)].map((_, i) => (
              <SkeletonCard key={i} />
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      {/* Breaking News Ticker */}
      <BreakingNews articles={latestArticles} />

      {/* Hero Section */}
      <HeroSection articles={heroArticles} />

      {/* Trending Categories Bar */}
      <TrendingBar
        categories={categories}
        activeSlug={activeCategory}
        onCategoryClick={setActiveCategory}
      />

      {/* Latest Stories Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-10">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-1 h-8 rounded-full" style={{ backgroundColor: "var(--accent)" }} />
          <h2 className="font-headline text-2xl font-bold" style={{ color: "var(--text-primary)" }}>
            {activeCategory === "all" ? "Latest Stories" : categories.find(c => c.slug === activeCategory)?.name || "Stories"}
          </h2>
          <span
            className="text-xs font-semibold px-2.5 py-1 rounded-full"
            style={{ backgroundColor: "var(--bg-tertiary)", color: "var(--text-muted)" }}
          >
            {filteredArticles.length} articles
          </span>
        </div>

        <motion.div
          key={activeCategory}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.3 }}
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {filteredArticles.slice(0, 6).map((article, i) => (
            <ArticleCard key={article.id} article={article} index={i} />
          ))}
        </motion.div>
      </section>

      {/* Category Sections */}
      {activeCategory === "all" && (
        <div className="space-y-12 pb-12">
          {categories
            .filter((cat) => articlesByCategory[cat.slug]?.length > 0)
            .slice(0, 5)
            .map((cat) => (
              <div key={cat.slug}>
                <hr className="news-divider max-w-7xl mx-auto" />
                <CategorySection
                  title={cat.name}
                  slug={cat.slug}
                  articles={articlesByCategory[cat.slug]}
                />
              </div>
            ))}
        </div>
      )}

      {/* AI Badge */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 pb-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="rounded-2xl p-8 sm:p-10 text-center"
          style={{ backgroundColor: "var(--bg-secondary)", border: "1px solid var(--border)" }}
        >
          <div className="flex justify-center mb-4">
            <div
              className="w-14 h-14 rounded-2xl flex items-center justify-center"
              style={{ backgroundColor: "var(--accent)" }}
            >
              <Zap className="w-7 h-7 text-white" />
            </div>
          </div>
          <h3 className="font-headline text-2xl font-bold mb-3" style={{ color: "var(--text-primary)" }}>
            Powered by AI Agents
          </h3>
          <p className="text-sm max-w-lg mx-auto leading-relaxed" style={{ color: "var(--text-muted)" }}>
            Every article is researched by multiple AI agents that scan hundreds of sources, cross-reference facts,
            and compile verified stories — all in real time. Source links are always provided for transparency.
          </p>
          <div className="flex justify-center items-center gap-6 mt-6 text-xs font-semibold" style={{ color: "var(--text-muted)" }}>
            <span className="flex items-center gap-1.5">
              <Newspaper className="w-4 h-4" /> Multi-source verification
            </span>
            <span className="flex items-center gap-1.5">
              <Zap className="w-4 h-4" /> Real-time updates
            </span>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
