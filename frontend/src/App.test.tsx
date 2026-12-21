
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
    }) as typeof onAuthStateChanged
  );

  return render(
    <AuthProvider>
      <App />
    </AuthProvider>
  );
}

describe("Memora dashboard", () => {
  it("renders the overview and prototype status", async () => {
    renderApp();

    expect(
      await screen.findByRole("heading", {
        name: /good day, welcome back/i,
      })
    ).toBeInTheDocument();

    expect(
      screen.getByText(/your firebase account authentication is connected/i)
    ).toBeInTheDocument();

    expect(screen.getByText("MVP in progress")).toBeInTheDocument();
  });

  it("shows the planned core areas", async () => {
    renderApp();

    expect(
      await screen.findByRole("heading", { name: "Your reminders" })
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "Memory corner" })
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "Your companion" })
    ).toBeInTheDocument();
  });
});
