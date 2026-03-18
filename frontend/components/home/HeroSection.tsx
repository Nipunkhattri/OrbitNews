"use client";

import Link from "next/link";
import Image from "next/image";
import { motion } from "framer-motion";
import { Clock, ArrowRight } from "lucide-react";
import { NewsArticle } from "@/types";
import { resolveImageUrl, timeAgo, truncate, getCategoryColor } from "@/lib/utils";

interface HeroSectionProps {
  articles: NewsArticle[];
}

export default function HeroSection({ articles }: HeroSectionProps) {
  if (articles.length === 0) return null;

  const mainArticle = articles[0];
  const sideArticles = articles.slice(1, 3);
  const mainCatColor = mainArticle.category ? getCategoryColor(mainArticle.category.slug) : "#6b7280";

  return (
    <section className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Main hero article */}
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
          className="lg:col-span-3"
        >
          <Link href={`/article/${mainArticle.id}`} className="group block relative rounded-2xl overflow-hidden">
            <div className="relative w-full aspect-[16/10]">
              <Image
                src={resolveImageUrl(mainArticle.image_url)}
                alt={mainArticle.title}
                fill
                className="object-cover transition-transform duration-700 group-hover:scale-105"
                sizes="(max-width: 1024px) 100vw, 60vw"
                priority
              />
              <div className="absolute inset-0 hero-overlay" />

              {/* Content overlay */}
              <div className="absolute bottom-0 left-0 right-0 p-6 sm:p-8">
                {mainArticle.category && (
                  <span
                    className="category-chip mb-3"
                    style={{ backgroundColor: mainCatColor, color: "#fff" }}
                  >
                    {mainArticle.category.name}
                  </span>
                )}
                <h1 className="font-headline text-2xl sm:text-3xl lg:text-4xl font-bold text-white leading-tight mb-3 drop-shadow-lg">
                  {mainArticle.title}
                </h1>
                <p className="text-white/80 text-sm sm:text-base leading-relaxed max-w-2xl line-clamp-2">
                  {truncate(mainArticle.summary, 180)}
                </p>
                <div className="flex items-center gap-4 mt-4 text-white/60 text-xs">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5" />
                    {timeAgo(mainArticle.created_at)}
                  </span>
                  <span className="flex items-center gap-1 text-white group-hover:underline">
                    Read more <ArrowRight className="w-3 h-3" />
                  </span>
                </div>
              </div>
            </div>
          </Link>
        </motion.div>

        {/* Side articles */}
        <div className="lg:col-span-2 flex flex-col gap-6">
          {sideArticles.map((article, i) => {
            const catColor = article.category ? getCategoryColor(article.category.slug) : "#6b7280";
            return (
              <motion.div
                key={article.id}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 + i * 0.15, duration: 0.4 }}
                className="flex-1"
              >
                <Link
                  href={`/article/${article.id}`}
                  className="group relative block rounded-xl overflow-hidden h-full"
                >
                  <div className="relative w-full h-full min-h-[200px]">
                    <Image
                      src={resolveImageUrl(article.image_url)}
                      alt={article.title}
                      fill
                      className="object-cover transition-transform duration-700 group-hover:scale-105"
                      sizes="(max-width: 1024px) 100vw, 40vw"
                    />
                    <div className="absolute inset-0 hero-overlay" />
                    <div className="absolute bottom-0 left-0 right-0 p-4 sm:p-5">
                      {article.category && (
                        <span
                          className="category-chip mb-2"
                          style={{ backgroundColor: catColor, color: "#fff" }}
                        >
                          {article.category.name}
                        </span>
                      )}
                      <h2 className="font-headline text-base sm:text-lg font-bold text-white leading-snug line-clamp-2">
                        {article.title}
                      </h2>
                      <div className="flex items-center gap-3 mt-2 text-white/60 text-xs">
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {timeAgo(article.created_at)}
                        </span>
                      </div>
                    </div>
                  </div>
                </Link>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
