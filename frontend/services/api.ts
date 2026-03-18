import axios from "axios";
import { Category, NewsArticle, NewsDetail, NewsFeedResponse } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 15000,
});

// ─── Helpers ────────────────────────────────────────────

/** Extract a display name from a URL (e.g. "https://reuters.com/article/..." → "reuters.com") */
export function getSourceDisplayName(url: string): string {
  try {
    const hostname = new URL(url).hostname.replace(/^www\./, "");
    return hostname;
  } catch {
    return url;
  }
}

// ─── API Functions ──────────────────────────────────────

let _categoriesCache: Category[] | null = null;

export async function getCategories(): Promise<Category[]> {
  if (_categoriesCache) return _categoriesCache;
  const { data } = await api.get<Category[]>("/news/categories");
  _categoriesCache = data;
  return data;
}

export async function getFeed(
  page: number = 1,
  limit: number = 20,
  categoryId?: number
): Promise<NewsFeedResponse> {
  const { data } = await api.get<NewsFeedResponse>("/news/feed", {
    params: { page, limit, category_id: categoryId },
  });
  return data;
}

export async function getTrending(): Promise<NewsArticle[]> {
  const { data } = await api.get<NewsArticle[]>("/news/trending");
  return data;
}

export async function getArticleDetail(id: number): Promise<NewsDetail> {
  const { data } = await api.get<NewsDetail>(`/news/${id}`);
  return data;
}

export async function getCategoryBySlug(slug: string): Promise<Category | undefined> {
  const cats = await getCategories();
  return cats.find((c) => c.slug === slug);
}

export async function searchNews(query: string): Promise<NewsArticle[]> {
  if (!query.trim()) return [];
  const { data } = await api.get<NewsArticle[]>("/news/search", {
    params: { q: query.trim() },
  });
  return data;
}
