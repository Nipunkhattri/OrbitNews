"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useTheme } from "next-themes";
import { Search, Menu, X, Sun, Moon, Zap } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useDebounce } from "@/hooks/useDebounce"; // Will create this
import { searchNews } from "@/services/api";
import { NewsArticle } from "@/types";
import { resolveImageUrl, getCategoryColor, timeAgo } from "@/lib/utils";
import Image from "next/image";
import { Clock } from "lucide-react";

const categories = [
  { name: "World", slug: "world" },
  { name: "Technology", slug: "technology" },
  { name: "Finance", slug: "finance" },
  { name: "Sports", slug: "sports" },
  { name: "Entertainment", slug: "entertainment" },
  { name: "Science", slug: "science" },
  { name: "Health", slug: "health" },
  { name: "Politics", slug: "politics" },
];

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<NewsArticle[]>([]);
  const [isSearching, setIsSearching] = useState(false);

  const { theme, setTheme } = useTheme();

  const debouncedSearch = useDebounce(searchQuery, 400);

  useEffect(() => {
    async function performSearch() {
      if (!debouncedSearch.trim()) {
        setSearchResults([]);
        setIsSearching(false);
        return;
      }
      
      setIsSearching(true);
      try {
        const results = await searchNews(debouncedSearch);
        setSearchResults(results);
      } catch (error) {
        console.error("Search failed:", error);
        setSearchResults([]);
      } finally {
        setIsSearching(false);
      }
    }
    
    performSearch();
  }, [debouncedSearch]);

  // Close search and clear
  const closeSearch = () => {
    setSearchOpen(false);
    setSearchQuery("");
    setSearchResults([]);
  };

  return (
    <header className="sticky top-0 z-50" style={{ backgroundColor: "var(--navbar-bg)" }}>
      {/* Top accent line */}
      <div className="h-1" style={{ background: "var(--accent)" }} />

      {/* Main navbar */}
      <div className="border-b" style={{ borderColor: "var(--border)" }}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="flex items-center justify-between h-16">
            {/* Logo */}
            <Link href="/" className="flex items-center gap-2 shrink-0">
              <div
                className="w-9 h-9 rounded-lg flex items-center justify-center"
                style={{ backgroundColor: "var(--accent)" }}
              >
                <Zap className="w-5 h-5 text-white" />
              </div>
              <div>
                <span className="font-headline text-xl font-bold" style={{ color: "var(--text-primary)" }}>
                  Samachar
                </span>
                <span className="text-xs font-semibold ml-1" style={{ color: "var(--accent)" }}>
                  AI
                </span>
              </div>
            </Link>

            {/* Desktop category links */}
            <nav className="hidden lg:flex items-center gap-1">
              {categories.map((cat) => (
                <Link
                  key={cat.slug}
                  href={`/category/${cat.slug}`}
                  className="px-3 py-2 text-sm font-medium rounded-md transition-colors hover:bg-[var(--bg-tertiary)]"
                  style={{ color: "var(--text-secondary)" }}
                >
                  {cat.name}
                </Link>
              ))}
            </nav>

            {/* Right actions */}
            <div className="flex items-center gap-2">
              {/* Search toggle */}
              <button
                onClick={() => searchOpen ? closeSearch() : setSearchOpen(true)}
                className="p-2 rounded-lg transition-colors hover:bg-[var(--bg-tertiary)]"
                style={{ color: "var(--text-secondary)" }}
                aria-label="Search"
              >
                <Search className="w-5 h-5" />
              </button>

              {/* Theme toggle */}
              <button
                onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
                className="p-2 rounded-lg transition-colors hover:bg-[var(--bg-tertiary)]"
                style={{ color: "var(--text-secondary)" }}
                aria-label="Toggle theme"
              >
                {theme === "dark" ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
              </button>

              {/* Mobile menu toggle */}
              <button
                onClick={() => setMobileOpen(!mobileOpen)}
                className="lg:hidden p-2 rounded-lg transition-colors hover:bg-[var(--bg-tertiary)]"
                style={{ color: "var(--text-secondary)" }}
                aria-label="Menu"
              >
                {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Search bar */}
      <AnimatePresence>
        {searchOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden border-b"
            style={{ borderColor: "var(--border)", backgroundColor: "var(--bg-secondary)" }}
          >
            <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5" style={{ color: "var(--text-muted)" }} />
                <input
                  type="text"
                  placeholder="Search news articles..."
                  autoFocus
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-11 pr-10 py-3 rounded-xl border outline-none text-sm transition-colors focus:ring-2"
                  style={{
                    backgroundColor: "var(--bg-primary)",
                    borderColor: "var(--border)",
                    color: "var(--text-primary)",
                  }}
                />
                {isSearching && (
                  <div className="absolute right-3 top-1/2 -translate-y-1/2">
                    <div className="w-4 h-4 border-2 border-t-transparent border-[var(--accent)] rounded-full animate-spin" />
                  </div>
                )}
                {searchQuery && !isSearching && (
                  <button onClick={() => setSearchQuery("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)] hover:text-[var(--text-primary)]">
                    <X className="w-4 h-4" />
                  </button>
                )}
              </div>

              {/* Search Results Dropdown */}
              {searchQuery && (
                <div 
                  className="absolute left-0 right-0 mt-2 max-h-[70vh] overflow-y-auto bg-[var(--bg-secondary)] border-b border-[var(--border)] shadow-xl z-50"
                  style={{ top: "100%" }}
                >
                  <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4">
                    {searchResults.length > 0 ? (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {searchResults.map((article) => (
                          <Link 
                            key={article.id} 
                            href={`/article/${article.id}`}
                            onClick={closeSearch}
                            className="flex gap-4 p-3 rounded-xl hover:bg-[var(--bg-tertiary)] transition-colors group"
                          >
                            <div className="relative w-24 h-16 sm:w-28 sm:h-20 rounded-md overflow-hidden shrink-0">
                              <Image
                                src={resolveImageUrl(article.image_url)}
                                alt={article.title}
                                fill
                                className="object-cover"
                                sizes="112px"
                              />
                            </div>
                            <div className="flex flex-col flex-1 min-w-0 py-1">
                              {article.category && (
                                <span className="text-[10px] uppercase font-bold tracking-wider mb-1 block w-fit" 
                                      style={{ color: getCategoryColor(article.category.slug) }}>
                                  {article.category.name}
                                </span>
                              )}
                              <h4 className="font-headline text-sm font-bold leading-snug line-clamp-2" style={{ color: "var(--text-primary)" }}>
                                {article.title}
                              </h4>
                              <span className="text-xs mt-auto flex items-center gap-1" style={{ color: "var(--text-muted)" }}>
                                <Clock className="w-3 h-3" />
                                {timeAgo(article.created_at)}
                              </span>
                            </div>
                          </Link>
                        ))}
                      </div>
                    ) : (
                      !isSearching && (
                        <div className="text-center py-8" style={{ color: "var(--text-muted)" }}>
                          No results found for "{searchQuery}"
                        </div>
                      )
                    )}
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Mobile menu */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="lg:hidden overflow-hidden border-b"
            style={{ borderColor: "var(--border)", backgroundColor: "var(--bg-secondary)" }}
          >
            <nav className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-col gap-1">
              {categories.map((cat) => (
                <Link
                  key={cat.slug}
                  href={`/category/${cat.slug}`}
                  onClick={() => setMobileOpen(false)}
                  className="px-4 py-3 text-sm font-medium rounded-lg transition-colors hover:bg-[var(--bg-tertiary)]"
                  style={{ color: "var(--text-secondary)" }}
                >
                  {cat.name}
                </Link>
              ))}
            </nav>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
