
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import App from "./App";
import { AuthProvider } from "./contexts/AuthContext";
import { onAuthStateChanged } from "firebase/auth";

vi.mock("firebase/auth", async (importOriginal) => {
  const actual = await importOriginal<typeof import("firebase/auth")>();

  return {
    ...actual,
    onAuthStateChanged: vi.fn(),
    getAuth: vi.fn(() => ({})),
  };
});

vi.mock("./lib/api", () => ({
  getMemories: vi.fn().mockResolvedValue([]),
  createMemory: vi.fn(),
  updateMemory: vi.fn(),
  deleteMemory: vi.fn(),

  getConversations: vi.fn().mockResolvedValue([]),
  createConversation: vi.fn(),
  getConversation: vi.fn(),
  deleteConversation: vi.fn(),
  sendChatMessage: vi.fn(),

  getReminders: vi.fn().mockResolvedValue([]),
  createReminder: vi.fn(),
  updateReminder: vi.fn(),
  deleteReminder: vi.fn(),
}));

function renderApp() {
  vi.mocked(onAuthStateChanged).mockImplementation(
    ((_auth, callback) => {
      const testUser = {
        uid: "test-user",
        email: "test@example.com",
      };

      if (typeof callback === "function") {
        callback(testUser as never);
      } else {
        callback.next(testUser as never);
      }

      return vi.fn();
    }) as typeof onAuthStateChanged,
  );

  return render(
    <AuthProvider>
      <App />
    </AuthProvider>,
  );
}

describe("Memora dashboard", () => {
  it("renders the overview and updated MVP status", async () => {
    renderApp();

    expect(
      await screen.findByRole("heading", {
        name: /good day, welcome back/i,
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByText(
        /your firebase authentication, memory saving, ai companion, and in-app reminders are connected/i,
      ),
    ).toBeInTheDocument();

    expect(screen.getByText("MVP in progress")).toBeInTheDocument();
  });

  it("shows dashboard summaries instead of full management panels", async () => {
    renderApp();

    expect(
      await screen.findByRole("heading", {
        name: "Upcoming reminders",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", {
        name: "Recently saved memories",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Your reminders"),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Your memories"),
    ).toBeInTheDocument();

    expect(
      screen.getByText("You have no pending reminders. Enjoy your day!"),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Your saved memories will appear here."),
    ).toBeInTheDocument();

    expect(
      screen.queryByRole("button", { name: "Add Reminder" }),
    ).not.toBeInTheDocument();

    expect(
      screen.queryByRole("button", { name: "Save memory" }),
    ).not.toBeInTheDocument();
  });

  it("provides shortcuts to the dedicated feature pages", async () => {
    renderApp();

    await screen.findByRole("heading", {
      name: "Upcoming reminders",
    });

    fireEvent.click(
      screen.getByRole("button", { name: "View reminders" }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Your reminders",
        level: 1,
      }),
    ).toBeInTheDocument();

    fireEvent.click(
      screen.getByRole("button", { name: "Overview" }),
    );

    await screen.findByRole("heading", {
      name: "Upcoming reminders",
    });

    fireEvent.click(
      screen.getByRole("button", { name: "View memories" }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Your memories",
        level: 1,
      }),
    ).toBeInTheDocument();
  });

  it("keeps the AI companion interface available on overview", async () => {
    renderApp();

    expect(
      await screen.findByRole("heading", {
        name: "Memora companion",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Start chatting" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("textbox", {
        name: "Message to Memora",
      }),
    ).toBeInTheDocument();
  });

  it("navigates from overview to memories and reminders", async () => {
    renderApp();

    expect(
      await screen.findByRole("heading", {
        name: "Good day, welcome back.",
        level: 1,
      }),
    ).toBeInTheDocument();

    fireEvent.click(
      screen.getByRole("button", { name: "My memories" }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Your memories",
        level: 1,
      }),
    ).toBeInTheDocument();

    expect(
     screen.getByRole("heading", { name: "My Memory Library" }),
    ).toBeInTheDocument();

    fireEvent.click(
      screen.getByRole("button", { name: "Reminders" }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Your reminders",
        level: 1,
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Add Reminder" }),
    ).toBeInTheDocument();
  });

  it("returns to overview when the logo is clicked", async () => {
    renderApp();

    await screen.findByRole("heading", {
      name: "Good day, welcome back.",
      level: 1,
    });

    fireEvent.click(
      screen.getByRole("button", { name: "My memories" }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Your memories",
        level: 1,
      }),
    ).toBeInTheDocument();

    fireEvent.click(
      screen.getByRole("link", { name: "Memora home" }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Good day, welcome back.",
        level: 1,
      }),
    ).toBeInTheDocument();
  });

  it("updates the active navigation item when switching pages", async () => {
    renderApp();

    await screen.findByRole("heading", {
      name: "Good day, welcome back.",
      level: 1,
    });

    const overviewButton = screen.getByRole("button", {
      name: "Overview",
    });

    const memoriesButton = screen.getByRole("button", {
      name: "My memories",
    });

    expect(overviewButton).toHaveAttribute("aria-current", "page");
    expect(memoriesButton).not.toHaveAttribute("aria-current");

    fireEvent.click(memoriesButton);

    expect(memoriesButton).toHaveAttribute("aria-current", "page");
    expect(overviewButton).not.toHaveAttribute("aria-current");
  });
});
