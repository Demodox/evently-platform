
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Navbar from "./Navbar";
import { useAuth } from "../context/AuthContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: vi.fn(),
}));

describe("Navbar", () => {
  const mockSignOut = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("shows Explore and Sign In for logged-out users", () => {
    useAuth.mockReturnValue({
      user: null,
      signOut: mockSignOut,
    });

    render(
      <MemoryRouter>
        <Navbar />
      </MemoryRouter>
    );

    expect(screen.getByText("Explore")).toBeInTheDocument();
    expect(screen.getByText("Sign In")).toBeInTheDocument();
    expect(screen.queryByText("My Bookings")).not.toBeInTheDocument();
  });

  it("shows user navigation and profile details", () => {
    useAuth.mockReturnValue({
      user: {
        name: "Test User",
        email: "user@example.com",
        role: "user",
      },
      signOut: mockSignOut,
    });

    render(
      <MemoryRouter>
        <Navbar />
      </MemoryRouter>
    );

    expect(screen.getByText("My Bookings")).toBeInTheDocument();
    expect(screen.getByText("Test User")).toBeInTheDocument();
    expect(screen.queryByText("Admin Dashboard")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Test User/i }));

    expect(screen.getByText("user@example.com")).toBeInTheDocument();
    expect(screen.getByText("Sign Out")).toBeInTheDocument();
  });

  it("shows Admin Dashboard for admin users", () => {
    useAuth.mockReturnValue({
      user: {
        name: "Admin User",
        email: "admin@example.com",
        role: "admin",
      },
      signOut: mockSignOut,
    });

    render(
      <MemoryRouter>
        <Navbar />
      </MemoryRouter>
    );

    expect(screen.getByText("Admin Dashboard")).toBeInTheDocument();
  });
});
