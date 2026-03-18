import Link from "next/link";
import { Zap } from "lucide-react";

const footerLinks = {
  Categories: [
    { label: "World", href: "/category/world" },
    { label: "Technology", href: "/category/technology" },
    { label: "Finance", href: "/category/finance" },
    { label: "Sports", href: "/category/sports" },
    { label: "Entertainment", href: "/category/entertainment" },
  ],
  "More Topics": [
    { label: "Science", href: "/category/science" },
    { label: "Health", href: "/category/health" },
    { label: "Politics", href: "/category/politics" },
    { label: "Business", href: "/category/business" },
    { label: "Environment", href: "/category/environment" },
  ],
  About: [
    { label: "About Us", href: "#" },
    { label: "How It Works", href: "#" },
    { label: "Privacy Policy", href: "#" },
    { label: "Terms of Service", href: "#" },
  ],
};

export default function Footer() {
  return (
    <footer style={{ backgroundColor: "var(--footer-bg)" }} className="text-gray-300">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {/* Brand */}
          <div className="lg:col-span-1">
            <Link href="/" className="flex items-center gap-2 mb-4">
              <div className="w-9 h-9 rounded-lg bg-red-600 flex items-center justify-center">
                <Zap className="w-5 h-5 text-white" />
              </div>
              <div>
                <span className="font-headline text-xl font-bold text-white">Samachar</span>
                <span className="text-xs font-semibold text-red-400 ml-1">AI</span>
              </div>
            </Link>
            <p className="text-sm text-gray-400 leading-relaxed">
              AI-powered news aggregation delivering verified, real-time stories from multiple sources.
              Stay informed with intelligent journalism.
            </p>
          </div>

          {/* Link columns */}
          {Object.entries(footerLinks).map(([title, links]) => (
            <div key={title}>
              <h3 className="text-sm font-semibold text-white uppercase tracking-wider mb-4">
                {title}
              </h3>
              <ul className="space-y-2">
                {links.map((link) => (
                  <li key={link.label}>
                    <Link
                      href={link.href}
                      className="text-sm text-gray-400 hover:text-white transition-colors"
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Bottom bar */}
        <div className="mt-12 pt-8 border-t border-gray-700/50 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-xs text-gray-500">
            &copy; {new Date().getFullYear()} Samachar AI. All rights reserved.
          </p>
          <p className="text-xs text-gray-500 flex items-center gap-1">
            Powered by AI Agents <Zap className="w-3 h-3 text-red-400" />
          </p>
        </div>
      </div>
    </footer>
  );
}
