"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { NewsArticle } from "@/types";
import { getCategoryColor } from "@/lib/utils";
import ArticleCard from "@/components/news/ArticleCard";

interface CategorySectionProps {
  title: string;
  slug: string;
  articles: NewsArticle[];
}

export default function CategorySection({ title, slug, articles }: CategorySectionProps) {
  if (articles.length === 0) return null;

  const accentColor = getCategoryColor(slug);

  return (
    <motion.section
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-50px" }}
      transition={{ duration: 0.5 }}
      className="max-w-7xl mx-auto px-4 sm:px-6"
    >
      {/* Section header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-1 h-8 rounded-full" style={{ backgroundColor: accentColor }} />
          <h2 className="font-headline text-2xl font-bold" style={{ color: "var(--text-primary)" }}>
            {title}
          </h2>
        </div>
        <Link
          href={`/category/${slug}`}
          className="flex items-center gap-1 text-sm font-medium transition-colors hover:underline"
          style={{ color: accentColor }}
        >
          View all <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      {/* Article grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {articles.slice(0, 3).map((article, i) => (
          <ArticleCard key={article.id} article={article} index={i} />
        ))}
      </div>
    </motion.section>
  );
}
