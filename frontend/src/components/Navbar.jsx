import { useState } from "react";
import { Link, NavLink } from "react-router-dom";
import {
  Ticket,
  UserRound,
  ChevronDown,
  LogOut,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, signOut } = useAuth();
  const [open, setOpen] = useState(false);

  const navLinkClass = ({ isActive }) =>
    `transition hover:text-violet-700 ${
      isActive ? "text-violet-700" : "text-slate-700"
    }`;

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
      <nav className="max-w-6xl mx-auto px-5 h-16 flex items-center justify-between">

        {/* Logo */}
        <Link
          to="/"
          className="flex items-center gap-2 font-black text-xl text-slate-900"
        >
          <span className="bg-violet-600 text-white p-2 rounded-xl">
            <Ticket size={19} />
          </span>
          evently
        </Link>

        {/* Navigation */}
        <div className="flex items-center gap-5 text-sm font-semibold">

          <NavLink to="/" className={navLinkClass}>
            Explore
          </NavLink>

          {user && (
            <NavLink to="/bookings" className={navLinkClass}>
              My Bookings
            </NavLink>
          )}

          {user?.role === "admin" && (
            <NavLink to="/admin" className={navLinkClass}>
              Admin Dashboard
            </NavLink>
          )}

          {/* Profile Dropdown */}
          {user && (
            <div className="relative">
              <button
                onClick={() => setOpen(!open)}
                className="flex items-center gap-2 border rounded-xl px-3 py-2 hover:bg-slate-50 transition"
              >
                <span className="bg-violet-100 text-violet-700 p-2 rounded-full">
                  <UserRound size={18} />
                </span>

                <span className="hidden sm:block max-w-28 truncate">
                  {user.name}
                </span>

                <ChevronDown size={16} />
              </button>

              {open && (
                <>
                  {/* Close dropdown when clicking outside */}
                  <div
                    className="fixed inset-0 z-20"
                    onClick={() => setOpen(false)}
                  />

                  <div className="absolute right-0 mt-3 w-64 bg-white border border-slate-200 rounded-xl shadow-xl z-30 overflow-hidden">

                    {/* User Information */}
                    <div className="p-4 border-b bg-slate-50">
                      <p className="font-bold text-slate-900">
                        {user.name}
                      </p>

                      <p className="text-xs text-slate-500 mt-1">
                        {user.email}
                      </p>

                      <span className="inline-block mt-2 text-xs font-semibold bg-violet-100 text-violet-700 px-2 py-1 rounded-full capitalize">
                        {user.role}
                      </span>
                    </div>

                    {/* Sign Out */}
                    <button
                      onClick={() => {
                        setOpen(false);
                        signOut();
                      }}
                      className="w-full flex items-center gap-3 px-4 py-3 text-red-600 hover:bg-red-50"
                    >
                      <LogOut size={17} />
                      Sign Out
                    </button>

                  </div>
                </>
              )}
            </div>
          )}

          {/* Login */}
          {!user && (
            <Link
              to="/login"
              className="bg-slate-900 text-white px-4 py-2 rounded-lg hover:bg-slate-800 transition"
            >
              Sign In
            </Link>
          )}

        </div>
      </nav>
    </header>
  );
}