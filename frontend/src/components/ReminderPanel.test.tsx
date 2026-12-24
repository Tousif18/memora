
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import ReminderPanel from "./ReminderPanel";

import {
  createReminder,
  deleteReminder,
  getReminders,
  updateReminder,
} from "../lib/api";

vi.mock("../lib/api", () => ({
  createReminder: vi.fn(),
  deleteReminder: vi.fn(),
  getReminders: vi.fn(),
  updateReminder: vi.fn(),
}));

const sampleReminder = {
  id: "reminder-1",
  title: "Take evening medicine",
  description: "After dinner",
  due_at: "2027-01-15T18:00:00Z",
  status: "pending" as const,
  created_at: "2026-12-20T10:00:00Z",
  updated_at: "2026-12-20T10:00:00Z",
};

const completedReminder = {
  ...sampleReminder,
  id: "reminder-2",
  title: "Call my family",
  description: "Sunday evening",
  status: "completed" as const,
};

const dismissedReminder = {
  ...sampleReminder,
  id: "reminder-3",
  title: "Buy groceries",
  description: "Milk and bread",
  status: "dismissed" as const,
};

describe("ReminderPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(getReminders).mockResolvedValue([]);
    vi.mocked(createReminder).mockResolvedValue(sampleReminder);
    vi.mocked(updateReminder).mockResolvedValue({
      ...sampleReminder,
      status: "completed",
    });
    vi.mocked(deleteReminder).mockResolvedValue(undefined);

    vi.spyOn(window, "confirm").mockReturnValue(true);
  });

  it("loads and displays existing reminders", async () => {
    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    render(<ReminderPanel />);

    expect(
      await screen.findByText("Take evening medicine"),
    ).toBeInTheDocument();

    expect(screen.getByText("After dinner")).toBeInTheDocument();
    expect(screen.getByText("1", { selector: "p" })).toBeInTheDocument();
    expect(getReminders).toHaveBeenCalledTimes(1);
  });

  it("opens the Add Reminder modal", async () => {
    const user = userEvent.setup();

    render(<ReminderPanel />);

    await user.click(
      screen.getByRole("button", { name: "Add Reminder" }),
    );

    expect(
      screen.getByRole("dialog", { name: "Add a new reminder" }),
    ).toBeInTheDocument();

    expect(
      screen.getByLabelText("Reminder title"),
    ).toHaveFocus();
  });

  it("closes the modal using Cancel", async () => {
    const user = userEvent.setup();

    render(<ReminderPanel />);

    await user.click(
      screen.getByRole("button", { name: "Add Reminder" }),
    );

    await user.click(screen.getByRole("button", { name: "Cancel" }));

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("closes the modal using Escape", async () => {
    const user = userEvent.setup();

    render(<ReminderPanel />);

    await user.click(
      screen.getByRole("button", { name: "Add Reminder" }),
    );

    await user.keyboard("{Escape}");

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("creates a reminder with the entered details", async () => {
    const user = userEvent.setup();

    render(<ReminderPanel />);

    await user.click(
      screen.getByRole("button", { name: "Add Reminder" }),
    );

    await user.type(
      screen.getByLabelText("Reminder title"),
      "Call my family",
    );

    await user.type(
      screen.getByLabelText(/Description/),
      "Call them in the evening",
    );

    const dateInput = screen.getByLabelText("Date and time");

    await user.clear(dateInput);
    await user.type(dateInput, "2027-01-15T18:00");

    await user.click(
      screen.getByRole("button", { name: "Save reminder" }),
    );

    await waitFor(() => {
      expect(createReminder).toHaveBeenCalledWith({
        title: "Call my family",
        description: "Call them in the evening",
        due_at: new Date("2027-01-15T18:00").toISOString(),
      });
    });

    expect(
      await screen.findByText("Reminder created successfully."),
    ).toBeInTheDocument();

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("searches reminders by title", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([
      sampleReminder,
      completedReminder,
    ]);

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.type(
      screen.getByRole("searchbox", { name: "Search reminders" }),
      "family",
    );

    expect(screen.getByText("Call my family")).toBeInTheDocument();
    expect(screen.queryByText("Take evening medicine")).not.toBeInTheDocument();
  });

  it("searches reminders by description", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([
      sampleReminder,
      completedReminder,
    ]);

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.type(
      screen.getByRole("searchbox", { name: "Search reminders" }),
      "Sunday",
    );

    expect(screen.getByText("Call my family")).toBeInTheDocument();
    expect(screen.queryByText("Take evening medicine")).not.toBeInTheDocument();
  });

  it("filters reminders by status", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([
      sampleReminder,
      completedReminder,
      dismissedReminder,
    ]);

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.click(screen.getByRole("button", { name: /Completed/ }));

    expect(screen.getByText("Call my family")).toBeInTheDocument();
    expect(screen.queryByText("Take evening medicine")).not.toBeInTheDocument();
    expect(screen.queryByText("Buy groceries")).not.toBeInTheDocument();
  });

  it("shows the empty state when no reminders exist", async () => {
    render(<ReminderPanel />);

    expect(
      await screen.findByText("Your schedule is clear"),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Add your first reminder" }),
    ).toBeInTheDocument();
  });

  it("marks a pending reminder as completed", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.click(screen.getByRole("button", { name: "Complete" }));

    await waitFor(() => {
      expect(updateReminder).toHaveBeenCalledWith(
        "reminder-1",
        { status: "completed" },
      );
    });

    expect(
      await screen.findByText("Reminder marked as completed."),
    ).toBeInTheDocument();
  });

  it("dismisses a pending reminder", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    vi.mocked(updateReminder).mockResolvedValue({
      ...sampleReminder,
      status: "dismissed",
    });

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.click(screen.getByRole("button", { name: "Dismiss" }));

    await waitFor(() => {
      expect(updateReminder).toHaveBeenCalledWith(
        "reminder-1",
        { status: "dismissed" },
      );
    });

    expect(
      await screen.findByText("Reminder dismissed."),
    ).toBeInTheDocument();
  });

  it("deletes a reminder after confirmation", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.click(
      screen.getByRole("button", { name: "Delete Take evening medicine" }),
    );

    await waitFor(() => {
      expect(deleteReminder).toHaveBeenCalledWith("reminder-1");
    });

    expect(window.confirm).toHaveBeenCalledWith(
      'Are you sure you want to delete "Take evening medicine"?',
    );

    expect(
      await screen.findByText("Reminder deleted successfully."),
    ).toBeInTheDocument();

    expect(
      screen.queryByText("Take evening medicine"),
    ).not.toBeInTheDocument();
  });

  it("displays an error when reminders cannot be loaded", async () => {
    vi.mocked(getReminders).mockRejectedValue(
      new Error("Unable to load reminders from the server."),
    );

    render(<ReminderPanel />);

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent(
      "Unable to load reminders from the server.",
    );
  });

  it("keeps the modal open when reminder creation fails", async () => {
    const user = userEvent.setup();

    vi.mocked(createReminder).mockRejectedValue(
      new Error("Unable to save reminder."),
    );

    render(<ReminderPanel />);

    await user.click(
      screen.getByRole("button", { name: "Add Reminder" }),
    );

    await user.type(
      screen.getByLabelText("Reminder title"),
      "Call my family",
    );

    const dateInput = screen.getByLabelText("Date and time");

    await user.clear(dateInput);
    await user.type(dateInput, "2027-01-15T18:00");

    await user.click(
      screen.getByRole("button", { name: "Save reminder" }),
    );

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent("Unable to save reminder.");

    expect(screen.getByRole("dialog")).toBeInTheDocument();
  });
});
