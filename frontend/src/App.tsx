
import { useState } from "react";
import { signOut } from "firebase/auth";
import {
  Bell,
  CalendarCheck,
  Heart,
  Home,
  LogOut,
  MessageCircle,
  NotebookPen,
  ShieldCheck,
  Sun,
} from "lucide-react";

import { auth } from "./lib/firebase";
import { useAuth } from "./contexts/AuthContext";
import AuthScreen from "./components/AuthScreen";
import MemoryPanel from "./components/MemoryPanel";
import ChatPanel from "./components/ChatPanel";
import ReminderPanel from "./components/ReminderPanel";

type DashboardView = "overview" | "memories" | "reminders";

const navigation = [
  { id: "overview", label: "Overview", icon: Home },
  { id: "memories", label: "My memories", icon: NotebookPen },
  { id: "reminders", label: "Reminders", icon: CalendarCheck },
] as const;

function App() {
  const { user, loading } = useAuth();
  const [activeView, setActiveView] =
    useState<DashboardView>("overview");

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-memora-canvas">
        <p className="text-sm text-memora-muted">
          Preparing your personal space...
        </p>
      </div>
    );
  }

  if (!user) {
    return <AuthScreen />;
  }

  const pageDetails = {
    overview: {
      title: "Good day, welcome back.",
      description:
        "A little space to keep your thoughts, routines, and moments together.",
    },
    memories: {
      title: "Your memories",
      description:
        "Keep meaningful thoughts, personal notes, and little details in one place.",
    },
    reminders: {
      title: "Your reminders",
      description:
        "Organise your day and keep track of the things that matter.",
    },
  };

  const currentPage = pageDetails[activeView];

  return (
    <div className="min-h-screen bg-memora-canvas text-memora-ink">
      <header className="border-b border-memora-line bg-white/90">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 sm:px-8">
          <a
            className="flex items-center gap-3"
            href="/"
            onClick={(event) => {
              event.preventDefault();
              setActiveView("overview");
            }}
            aria-label="Memora home"
          >
            <span className="grid h-10 w-10 place-items-center rounded-2xl bg-memora-green text-white">
              <Heart size={21} strokeWidth={2.3} />
            </span>

            <span>
              <span className="block text-xl font-semibold tracking-tight">
                memora
              </span>
              <span className="block text-xs text-memora-muted">
                Everyday care, made simpler
              </span>
            </span>
          </a>

          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-memora-muted sm:block">
              A gentle space for your day
            </span>

            <button
              className="rounded-full border border-memora-line p-2.5 text-memora-muted"
              aria-label="Notifications (not connected)"
              title="Notifications are not connected yet"
              type="button"
            >
              <Bell size={18} />
            </button>

            <div className="hidden max-w-48 truncate text-sm text-memora-muted sm:block">
              {user.email}
            </div>

            <button
              type="button"
              onClick={() => void signOut(auth)}
              className="inline-flex items-center gap-2 rounded-xl border border-memora-line px-3 py-2 text-xs font-medium text-memora-ink transition hover:bg-memora-canvas"
              aria-label="Sign out"
              title="Sign out of Memora"
            >
              <LogOut size={15} />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-8 px-5 py-8 sm:px-8 lg:grid-cols-[220px_minmax(0,1fr)] lg:py-10">
        <aside>
          <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-[0.16em] text-memora-muted">
            Your space
          </p>

          <nav
            aria-label="Main navigation"
            className="flex gap-2 overflow-x-auto lg:flex-col"
          >
            {navigation.map(({ id, label, icon: Icon }) => {
              const active = activeView === id;

              return (
                <button
                  key={id}
                  type="button"
                  onClick={() => setActiveView(id)}
                  aria-current={active ? "page" : undefined}
                  className={`flex shrink-0 items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                    active
                      ? "bg-memora-pale text-memora-green"
                      : "text-memora-muted hover:bg-white"
                  }`}
                >
                  <Icon size={18} />
                  {label}
                </button>
              );
            })}
          </nav>

          <div className="mt-8 hidden rounded-2xl border border-memora-line bg-white p-4 lg:block">
            <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-xl bg-memora-pale text-memora-green">
              <ShieldCheck size={19} />
            </div>

            <p className="text-sm font-semibold">
              Your privacy matters
            </p>

            <p className="mt-1 text-xs leading-5 text-memora-muted">
              Caregiver sharing will be optional and permission-based.
            </p>
          </div>
        </aside>

        <main className="min-w-0">
          <section className="mb-8">
            <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-white px-3 py-1.5 text-xs font-medium text-memora-green shadow-sm">
              {activeView === "overview" ? (
                <>
                  <Sun size={14} />
                  A fresh start
                </>
              ) : (
                <>
                  <Heart size={14} />
                  Your personal space
                </>
              )}
            </div>

            <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
              {currentPage.title}
            </h1>

            <p className="mt-2 max-w-xl text-sm leading-6 text-memora-muted sm:text-base">
              {currentPage.description}
            </p>
          </section>

          {activeView === "overview" && (
            <>
              <section className="grid gap-4 md:grid-cols-2">
                <ReminderPanel />
                <MemoryPanel />

                <article className="rounded-3xl bg-white p-6 shadow-soft">
                  <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f8e9e9] text-[#a45e62]">
                    <Heart size={21} />
                  </div>

                  <h2 className="text-lg font-semibold">
                    How are you feeling?
                  </h2>

                  <p className="mt-1 text-sm text-memora-muted">
                    A small check-in, whenever you feel like it.
                  </p>

                  <div className="mt-5 flex gap-2">
                    {["🙂", "😐", "😔"].map((mood) => (
                      <span
                        key={mood}
                        className="grid h-11 w-11 place-items-center rounded-xl border border-memora-line bg-memora-canvas text-xl"
                        aria-hidden="true"
                      >
                        {mood}
                      </span>
                    ))}
                  </div>

                  <p className="mt-3 text-xs text-memora-muted">
                    Mood check-ins are still under development.
                  </p>
                </article>
              </section>

              <section className="mt-6">
                <ChatPanel />
              </section>

              <section className="mt-6 flex flex-col gap-3 rounded-2xl border border-memora-line bg-white px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="flex items-start gap-3">
                  <MessageCircle
                    size={19}
                    className="mt-0.5 shrink-0 text-memora-green"
                  />

                  <div>
                    <p className="text-sm font-semibold">
                      A note about this preview
                    </p>

                    <p className="mt-1 text-xs leading-5 text-memora-muted">
                      Your Firebase authentication, memory saving, AI
                      companion, and in-app reminders are connected.
                      Mood tracking and notifications are still under
                      development.
                    </p>
                  </div>
                </div>

                <span className="shrink-0 self-start rounded-full bg-memora-pale px-3 py-1 text-xs font-semibold text-memora-green">
                  MVP in progress
                </span>
              </section>
            </>
          )}

          {activeView === "memories" && (
            <section>
              <MemoryPanel />
            </section>
          )}

          {activeView === "reminders" && (
            <section>
              <ReminderPanel />
            </section>
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
