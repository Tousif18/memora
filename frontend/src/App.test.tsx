
import { render, screen } from "@testing-library/react";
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

  it("shows the dashboard areas and AI companion interface", async () => {
    renderApp();

    expect(
      await screen.findByRole("heading", { name: "Your reminders" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "Memory corner" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "How are you feeling?" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "Memora companion" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Add reminder" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Start chatting" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("textbox", { name: "Message to Memora" }),
    ).toBeInTheDocument();
  });
});
