
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import Home from "./Home";

const mocks = vi.hoisted(() => ({
  getEvents: vi.fn(),
  searchEvents: vi.fn(),
  createCheckout: vi.fn(),
  processMockPayment: vi.fn(),
  getCategories: vi.fn(),
}));

vi.mock("../services/api", () => ({
  getEvents: mocks.getEvents,
  searchEvents: mocks.searchEvents,
  createCheckout: mocks.createCheckout,
  processMockPayment: mocks.processMockPayment,
  getCategories: mocks.getCategories,
}));

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: { id: 1 } }),
}));

vi.mock("../components/EventCard", () => ({
  default: ({ event, onBook }) => (
    <button onClick={() => onBook(event)}>
      Book {event.name}
    </button>
  ),
}));

const event = {
  id: 1,
  name: "Summer Concert",
  ticket_price: "500.00",
  available_seats: 10,
};

const checkoutResponse = {
  booking: {
    id: 100,
    tickets: 2,
    total_amount: "1000.00",
    status: "pending",
  },
  payment: {
    id: 200,
    status: "pending",
    amount: "1000.00",
    currency: "INR",
  },
};

async function openBooking() {
  fireEvent.click(
    await screen.findByRole("button", {
      name: "Book Summer Concert",
    })
  );

  return document.querySelector('input[type="number"]');
}

async function startCheckout(tickets = "1") {
  const ticketInput = await openBooking();

  fireEvent.change(ticketInput, {
    target: { value: tickets },
  });

  fireEvent.click(
    screen.getByRole("button", {
      name: "Proceed to checkout",
    })
  );
}

describe("Home checkout and payment flow", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    mocks.getEvents.mockResolvedValue({
      data: [event],
    });

    mocks.searchEvents.mockResolvedValue({
      data: [event],
    });

    mocks.getCategories.mockResolvedValue({
      data: [],
    });
  });

  it("allows retrying checkout after a failed request", async () => {
    mocks.createCheckout
      .mockRejectedValueOnce(new Error("Network error"))
      .mockResolvedValueOnce({ data: checkoutResponse });

    render(<Home />);

    await startCheckout("2");

    expect(
      await screen.findByText("Checkout failed. Please try again.")
    ).toBeTruthy();

    fireEvent.click(
      screen.getByRole("button", {
        name: "Proceed to checkout",
      })
    );

    await screen.findByRole("button", {
      name: "Simulate successful payment",
    });

    expect(mocks.createCheckout).toHaveBeenCalledTimes(2);
    expect(mocks.createCheckout).toHaveBeenNthCalledWith(1, 1, 2);
    expect(mocks.createCheckout).toHaveBeenNthCalledWith(2, 1, 2);
  });

  it("allows creating a new checkout after completing a previous one", async () => {
    mocks.createCheckout.mockResolvedValue({
      data: checkoutResponse,
    });

    mocks.processMockPayment.mockResolvedValue({
      data: {
        booking: { id: 100, status: "confirmed" },
        payment: { id: 200, status: "succeeded" },
      },
    });

    render(<Home />);

    await startCheckout();

    fireEvent.click(
      await screen.findByRole("button", {
        name: "Simulate successful payment",
      })
    );

    await waitFor(() => {
      expect(mocks.processMockPayment).toHaveBeenCalledWith(
        200,
        "success"
      );
    });

    await startCheckout();

    await screen.findByRole("button", {
      name: "Simulate successful payment",
    });

    expect(mocks.createCheckout).toHaveBeenCalledTimes(2);
    expect(mocks.createCheckout).toHaveBeenNthCalledWith(1, 1, 1);
    expect(mocks.createCheckout).toHaveBeenNthCalledWith(2, 1, 1);
  });

  it("processes a successful mock payment", async () => {
    mocks.createCheckout.mockResolvedValue({
      data: checkoutResponse,
    });

    mocks.processMockPayment.mockResolvedValue({
      data: {
        booking: { id: 100, status: "confirmed" },
        payment: { id: 200, status: "succeeded" },
      },
    });

    render(<Home />);

    await startCheckout("2");

    fireEvent.click(
      await screen.findByRole("button", {
        name: "Simulate successful payment",
      })
    );

    await waitFor(() => {
      expect(mocks.processMockPayment).toHaveBeenCalledWith(
        200,
        "success"
      );
    });
  });

  it("processes a failed mock payment", async () => {
    mocks.createCheckout.mockResolvedValue({
      data: checkoutResponse,
    });

    mocks.processMockPayment.mockResolvedValue({
      data: {
        booking: { id: 100, status: "cancelled" },
        payment: { id: 200, status: "failed" },
      },
    });

    render(<Home />);

    await startCheckout("2");

    fireEvent.click(
      await screen.findByRole("button", {
        name: "Simulate failed payment",
      })
    );

    await waitFor(() => {
      expect(mocks.processMockPayment).toHaveBeenCalledWith(
        200,
        "failure"
      );
    });
  });
});
