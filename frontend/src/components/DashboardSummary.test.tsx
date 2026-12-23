
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import DashboardSummary from "./DashboardSummary";
import { getMemories, getReminders } from "../lib/api";

vi.mock("../lib/api", () => ({
  getMemories: vi.fn(),
  getReminders: vi.fn(),
}));

const memories = [
  {
    id: "memory-1",
    title: "Older memory",
    content: "An older note",
    created_at: "2026-01-01T10:00:00Z",
    updated_at: "2026-01-01T10:00:00Z",
  },
  {
    id: "memory-2",
    title: "Recent memory",
    content: "A recent note",
    created_at: "2026-03-01T10:00:00Z",
    updated_at: "2026-03-01T10:00:00Z",
  },
];

const reminders = [
  {
    id: "reminder-1",
    title: "Upcoming appointment",
    description: null,
    due_at: "2099-01-01T10:00:00Z",
    status: "pending" as const,
    created_at: "2026-01-01T10:00:00Z",
    updated_at: "2026-01-01T10:00:00Z",
  },
  {
    id: "reminder-2",
    title: "Overdue task",
    description: null,
    due_at: "2020-01-01T10:00:00Z",
    status: "pending" as const,
    created_at: "2026-01-01T10:00:00Z",
    updated_at: "2026-01-01T10:00:00Z",
  },
  {
    id: "reminder-3",
    title: "Completed task",
    description: null,
    due_at: "2025-01-01T10:00:00Z",
    status: "completed" as const,
    created_at: "2025-01-01T10:00:00Z",
    updated_at: "2025-01-01T10:00:00Z",
  },
];

describe("DashboardSummary", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(getMemories).mockResolvedValue(memories);
    vi.mocked(getReminders).mockResolvedValue(reminders);
  });

  it("displays the correct memory and pending reminder counts", async () => {
    render(<DashboardSummary onNavigate={vi.fn()} />);

    expect(await screen.findByText("Recent memory")).toBeInTheDocument();

    expect(screen.getAllByText("2", { selector: "p" })).toHaveLength(2);

    expect(
      screen.getByText("Upcoming appointment"),
    ).toBeInTheDocument();
  });

  it("sorts reminders by due date and identifies overdue reminders", async () => {
    render(<DashboardSummary onNavigate={vi.fn()} />);

    const upcoming = await screen.findByText("Upcoming appointment");

    expect(upcoming).toBeInTheDocument();
    expect(screen.getByText("Overdue task")).toBeInTheDocument();
    expect(screen.getByText("Overdue")).toBeInTheDocument();

    expect(screen.queryByText("Completed task")).not.toBeInTheDocument();
  });

  it("displays recent memories in newest-first order", async () => {
    render(<DashboardSummary onNavigate={vi.fn()} />);

    const recent = await screen.findByText("Recent memory");
    const older = screen.getByText("Older memory");

    expect(recent).toBeInTheDocument();
    expect(older).toBeInTheDocument();

    expect(
      recent.compareDocumentPosition(older) &
        Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
  });

  it("navigates to the dedicated feature pages", async () => {
    const onNavigate = vi.fn();

    render(<DashboardSummary onNavigate={onNavigate} />);

    await screen.findByText("Recent memory");

    fireEvent.click(
      screen.getByRole("button", { name: "View reminders" }),
    );

    expect(onNavigate).toHaveBeenCalledWith("reminders");

    fireEvent.click(
      screen.getByRole("button", { name: "View memories" }),
    );

    expect(onNavigate).toHaveBeenCalledWith("memories");
  });

  it("displays empty states when there are no records", async () => {
    vi.mocked(getMemories).mockResolvedValue([]);
    vi.mocked(getReminders).mockResolvedValue([]);

    render(<DashboardSummary onNavigate={vi.fn()} />);

    expect(
      await screen.findByText(
        "You have no pending reminders. Enjoy your day!",
      ),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Your saved memories will appear here."),
    ).toBeInTheDocument();
  });

  it("displays errors when data cannot be loaded", async () => {
    vi.mocked(getMemories).mockRejectedValue(
      new Error("Memory service unavailable"),
    );

    vi.mocked(getReminders).mockRejectedValue(
      new Error("Reminder service unavailable"),
    );

    render(<DashboardSummary onNavigate={vi.fn()} />);

    expect(
      await screen.findByText("Could not load memory count."),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Could not load reminder count."),
    ).toBeInTheDocument();
  });
});
