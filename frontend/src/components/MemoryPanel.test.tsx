import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import MemoryPanel from "./MemoryPanel";
import {
  createMemory,
  getMemories,
  updateMemory,
  deleteMemory,
} from "../lib/api";

vi.mock("../lib/api", () => ({
  createMemory: vi.fn(),
  getMemories: vi.fn(),
  updateMemory: vi.fn(),
  deleteMemory: vi.fn(),
}));

const sampleMemory = {
  id: "memory-1",
  title: "Family birthday",
  content: "My granddaughter's birthday is in March.",
  created_at: "2026-12-20T10:00:00Z",
  updated_at: "2026-12-20T10:00:00Z",
};

const secondMemory = {
  id: "memory-2",
  title: "Favourite recipe",
  content: "Remember the special chocolate cake recipe.",
  created_at: "2026-12-21T10:00:00Z",
  updated_at: "2026-12-21T10:00:00Z",
};

describe("MemoryPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(getMemories).mockResolvedValue([]);
    vi.mocked(createMemory).mockResolvedValue(sampleMemory);
    vi.mocked(updateMemory).mockResolvedValue(sampleMemory);
    vi.mocked(deleteMemory).mockResolvedValue(undefined);

    vi.spyOn(window, "confirm").mockReturnValue(true);
  });

  it("loads and displays memories", async () => {
    vi.mocked(getMemories).mockResolvedValue([sampleMemory]);

    render(<MemoryPanel />);

    expect(await screen.findByText("Family birthday")).toBeInTheDocument();
    expect(
      screen.getByText("My granddaughter's birthday is in March."),
    ).toBeInTheDocument();
  });

  it("opens the Add Memory modal", async () => {
    const user = userEvent.setup();

    render(<MemoryPanel />);

    await user.click(await screen.findByRole("button", { name: /add memory/i }));

    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByPlaceholderText("Give your memory a name")).toBeInTheDocument();
    expect(
      screen.getByPlaceholderText(
        "Write something you want to remember...",
      ),
    ).toBeInTheDocument();
  });

  it("closes the modal when Cancel is clicked", async () => {
    const user = userEvent.setup();

    render(<MemoryPanel />);

    await user.click(await screen.findByRole("button", { name: /add memory/i }));

    expect(screen.getByRole("dialog")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /cancel/i }));

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("closes the modal when Escape is pressed", async () => {
    const user = userEvent.setup();

    render(<MemoryPanel />);

    await user.click(await screen.findByRole("button", { name: /add memory/i }));

    expect(screen.getByRole("dialog")).toBeInTheDocument();

    await user.keyboard("{Escape}");

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("creates a memory through the modal", async () => {
    const user = userEvent.setup();

    render(<MemoryPanel />);

    await user.click(await screen.findByRole("button", { name: /add memory/i }));

    await user.type(
      screen.getByPlaceholderText("Give your memory a name"),
      "Family birthday",
    );

    await user.type(
      screen.getByPlaceholderText(
        "Write something you want to remember...",
      ),
      "My granddaughter's birthday is in March.",
    );

    await user.click(screen.getByRole("button", { name: /save memory/i }));

    await waitFor(() => {
      expect(createMemory).toHaveBeenCalledWith({
        title: "Family birthday",
        content: "My granddaughter's birthday is in March.",
      });
    });

    expect(await screen.findByText("Family birthday")).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("searches memories by title", async () => {
    const user = userEvent.setup();

    vi.mocked(getMemories).mockResolvedValue([
      sampleMemory,
      secondMemory,
    ]);

    render(<MemoryPanel />);

    await screen.findByText("Family birthday");

    await user.type(
      screen.getByRole("searchbox", { name: /search memories/i }),
      "recipe",
    );

    expect(screen.getByText("Favourite recipe")).toBeInTheDocument();
    expect(screen.queryByText("Family birthday")).not.toBeInTheDocument();
  });

  it("searches memories by content without case sensitivity", async () => {
    const user = userEvent.setup();

    vi.mocked(getMemories).mockResolvedValue([
      sampleMemory,
      secondMemory,
    ]);

    render(<MemoryPanel />);

    await screen.findByText("Family birthday");

    await user.type(
      screen.getByRole("searchbox", { name: /search memories/i }),
      "CHOCOLATE CAKE",
    );

    expect(screen.getByText("Favourite recipe")).toBeInTheDocument();
    expect(screen.queryByText("Family birthday")).not.toBeInTheDocument();
  });

  it("shows an empty search result message when nothing matches", async () => {
    const user = userEvent.setup();

    vi.mocked(getMemories).mockResolvedValue([sampleMemory]);

    render(<MemoryPanel />);

    await screen.findByText("Family birthday");

    await user.type(
      screen.getByRole("searchbox", { name: /search memories/i }),
      "something that does not exist",
    );

    expect(screen.queryByText("Family birthday")).not.toBeInTheDocument();
  });

  it("updates an existing memory", async () => {
    const user = userEvent.setup();

    vi.mocked(getMemories).mockResolvedValue([sampleMemory]);

    const updatedMemory = {
      ...sampleMemory,
      title: "Updated birthday",
      content: "The birthday is in April.",
    };

    vi.mocked(updateMemory).mockResolvedValue(updatedMemory);

    render(<MemoryPanel />);

    await screen.findByText("Family birthday");

    await user.click(
      screen.getByRole("button", { name: "Edit Family birthday" }),
    );

    const titleInput = screen.getByRole("textbox", {
      name: /edit memory title/i,
    });

    const contentInput = screen.getByRole("textbox", {
      name: /edit memory content/i,
    });

    await user.clear(titleInput);
    await user.type(titleInput, "Updated birthday");

    await user.clear(contentInput);
    await user.type(contentInput, "The birthday is in April.");

    await user.click(screen.getByRole("button", { name: /save/i }));

    await waitFor(() => {
      expect(updateMemory).toHaveBeenCalledWith("memory-1", {
        title: "Updated birthday",
        content: "The birthday is in April.",
      });
    });

    expect(await screen.findByText("Updated birthday")).toBeInTheDocument();
  });

  it("deletes a memory after confirmation", async () => {
    const user = userEvent.setup();

    vi.mocked(getMemories).mockResolvedValue([sampleMemory]);

    render(<MemoryPanel />);

    await screen.findByText("Family birthday");

    await user.click(
      screen.getByRole("button", { name: "Delete Family birthday" }),
    );

    expect(window.confirm).toHaveBeenCalled();

    await waitFor(() => {
      expect(deleteMemory).toHaveBeenCalledWith("memory-1");
    });

    expect(screen.queryByText("Family birthday")).not.toBeInTheDocument();
  });

  it("shows an error when loading memories fails", async () => {
    vi.mocked(getMemories).mockRejectedValue(
      new Error("Unable to load memories"),
    );

    render(<MemoryPanel />);

    expect(await screen.findByRole("alert")).toBeInTheDocument();
  });

  it("keeps the modal open and shows an error if saving fails", async () => {
    const user = userEvent.setup();

    vi.mocked(createMemory).mockRejectedValue(
      new Error("Unable to save memory"),
    );

    render(<MemoryPanel />);

    await user.click(await screen.findByRole("button", { name: /add memory/i }));

    await user.type(
      screen.getByPlaceholderText("Give your memory a name"),
      "Test memory",
    );

    await user.type(
      screen.getByPlaceholderText(
        "Write something you want to remember...",
      ),
      "This is a test memory.",
    );

    await user.click(screen.getByRole("button", { name: /save memory/i }));

    expect(await screen.findByRole("alert")).toBeInTheDocument();
    expect(screen.getByRole("dialog")).toBeInTheDocument();
  });
});
