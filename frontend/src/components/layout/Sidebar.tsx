import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  FileText,
  Search,
  MessageSquare,
  BookOpen,
  Settings,
  Shield,
} from "lucide-react";

const navItems = [
  { to: "/", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/documents", icon: FileText, label: "Documents" },
  { to: "/analysis", icon: Search, label: "Analysis" },
  { to: "/chat", icon: MessageSquare, label: "Q&A Chat" },
  { to: "/regulations", icon: BookOpen, label: "Regulations" },
  { to: "/settings", icon: Settings, label: "Settings" },
];

export default function Sidebar() {
  return (
    <aside className="fixed left-0 top-0 h-screen w-64 bg-navy-900 text-white flex flex-col">
      <div className="px-6 py-5 border-b border-navy-700">
        <div className="flex items-center gap-3">
          <Shield className="h-8 w-8 text-navy-300" />
          <div>
            <h1 className="text-lg font-bold tracking-tight">AeroLaw</h1>
            <p className="text-xs text-navy-400">Aviation Legal Intelligence</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/"}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-navy-700 text-white"
                  : "text-navy-300 hover:bg-navy-800 hover:text-white"
              }`
            }
          >
            <item.icon className="h-5 w-5" />
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="px-6 py-4 border-t border-navy-700">
        <p className="text-xs text-navy-500">AeroLaw v0.1.0</p>
      </div>
    </aside>
  );
}
