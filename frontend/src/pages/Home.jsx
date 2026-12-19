import { useEffect, useState } from "react";
import { Search, CheckCircle, XCircle, X } from "lucide-react";
import {
  getEvents,
  searchEvents,
  createCheckout,
  processMockPayment,
  getCategories,
} from "../services/api";

import { useAuth } from "../context/AuthContext";
import EventCard from "../components/EventCard";

export default function Home() {
  const [events, setEvents] = useState([]);
  const [categories, setCategories] = useState([]);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [selected, setSelected] = useState(null);
  const [tickets, setTickets] = useState(1);
  const [message, setMessage] = useState(null);
  const [booking, setBooking] = useState(false);
  const [checkout, setCheckout] = useState(null);
  const [paymentLoading, setPaymentLoading] = useState(false);

  const { user } = useAuth();

  async function load() {
    const { data } = query || category
      ? await searchEvents({
          name: query || undefined,
          category: category || undefined,
        })
      : await getEvents();

    setEvents(data);
  }

  useEffect(() => {
    load().catch(() =>
      setMessage({
        type: "error",
        text: "Could not load events. Is the API running?",
      })
    );

    getCategories()
      .then(({ data }) => {
        setCategories(data);
      })
      .catch(() => {
        setMessage({
          type: "error",
          text: "Could not load categories.",
        });
      });
  }, []);

  async function submitBooking() {
    if (!user) {
      setMessage({
        type: "error",
        text: "Please sign in before booking.",
      });
      return;
    }

    if (!selected || booking) return;

    const ticketCount = Number(tickets);

    if (
      !Number.isInteger(ticketCount) ||
      ticketCount < 1 ||
      ticketCount > selected.available_seats
    ) {
      setMessage({
        type: "error",
        text: "Please enter a valid number of tickets.",
      });
      return;
    }

    setBooking(true);
    setMessage(null);

    try {
      const { data } = await createCheckout(
        selected.id,
        ticketCount
      );

      setCheckout(data);
      setSelected(null);
      setTickets(1);

      await load().catch(() => {});
    } catch (error) {
      setMessage({
        type: "error",
        text:
          error.response?.data?.detail ||
          "Checkout failed. Please try again.",
      });
    } finally {
      setBooking(false);
    }
  }

  async function handlePayment(outcome) {
    if (!checkout || paymentLoading) return;

    setPaymentLoading(true);
    setMessage(null);

    try {
      await processMockPayment(
        checkout.payment.id,
        outcome
      );

      setMessage({
        type: outcome === "success" ? "success" : "error",
        text:
          outcome === "success"
            ? `Payment successful! Booking #${checkout.booking.id} confirmed.`
            : "Payment failed. Your booking was cancelled and seats were restored.",
      });

      setCheckout(null);
      await load().catch(() => {});
    } catch (error) {
      setMessage({
        type: "error",
        text:
          error.response?.data?.detail ||
          "Payment processing failed.",
      });
    } finally {
      setPaymentLoading(false);
    }
  }

  return (
    <main className="max-w-6xl mx-auto px-5 py-10">
      <section className="rounded-3xl bg-slate-950 text-white p-8 md:p-12 mb-9 overflow-hidden relative">
        <div className="relative z-10 max-w-xl">
          <p className="text-violet-300 uppercase tracking-[.22em] text-xs font-bold">
            Make room for memories
          </p>

          <h1 className="text-4xl md:text-5xl font-black leading-tight mt-3">
            Find your next{" "}
            <span className="text-violet-300">
              experience.
            </span>
          </h1>

          <p className="text-slate-300 mt-4">
            Discover concerts, conferences, sports and more.
          </p>
        </div>

        <div className="absolute -right-12 -bottom-32 w-80 h-80 rounded-full bg-violet-600/30 blur-3xl" />
      </section>

      <div className="flex flex-col md:flex-row gap-3 mb-7">
        <div className="flex-1 flex items-center gap-2 bg-white border rounded-xl px-4">
          <Search size={18} className="text-slate-400" />

          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && load()}
            placeholder="Search events by name..."
            className="w-full py-3 outline-none"
          />
        </div>

        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="bg-white border rounded-xl px-4 py-3"
        >
          <option value="">All categories</option>

          {categories.map((item) => (
            <option key={item.id} value={item.name}>
              {item.name}
            </option>
          ))}
        </select>

        <button
          onClick={() => load()}
          className="bg-slate-900 text-white rounded-xl px-6 py-3 font-semibold"
        >
          Search
        </button>
      </div>

      {message && (
        <div
          role="status"
          aria-live="polite"
          className={`mb-6 p-4 rounded-xl border flex items-start justify-between gap-3 ${
            message.type === "success"
              ? "bg-emerald-50 border-emerald-200 text-emerald-800"
              : "bg-red-50 border-red-200 text-red-700"
          }`}
        >
          <div className="flex items-start gap-3">
            {message.type === "success" ? (
              <CheckCircle
                className="shrink-0 mt-0.5"
                size={21}
              />
            ) : (
              <XCircle
                className="shrink-0 mt-0.5"
                size={21}
              />
            )}

            <p className="text-sm font-semibold">
              {message.text}
            </p>
          </div>

          <button
            onClick={() => setMessage(null)}
            aria-label="Dismiss notification"
            className="shrink-0"
          >
            <X size={18} />
          </button>
        </div>
      )}

      <div className="flex justify-between items-end mb-5">
        <div>
          <p className="text-violet-700 text-xs font-bold uppercase tracking-widest">
            The calendar
          </p>

          <h2 className="text-2xl font-extrabold mt-1">
            Upcoming events
          </h2>
        </div>

        <span className="text-sm text-slate-500">
          {events.length} events
        </span>
      </div>

      {events.length ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {events.map((event) => (
            <EventCard
              key={event.id}
              event={event}
              onBook={(event) => {
                setMessage(null);
                setTickets(1);
                setSelected(event);
              }}
            />
          ))}
        </div>
      ) : (
        <div className="bg-white border rounded-2xl p-12 text-center text-slate-500">
          No upcoming events found.
        </div>
      )}

      {selected && (
        <div className="fixed inset-0 bg-slate-950/60 z-30 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl p-6 w-full max-w-md">
            <h3 className="text-xl font-bold">
              Book {selected.name}
            </h3>

            <p className="text-slate-500 text-sm mt-2">
              ₹{selected.ticket_price} per ticket ·{" "}
              {selected.available_seats} available
            </p>

            <label className="block text-sm font-semibold mt-5">
              Number of tickets
            </label>

            <input
              type="number"
              min="1"
              max={selected.available_seats}
              value={tickets}
              onChange={(e) => setTickets(e.target.value)}
              className="w-full border rounded-lg p-3 mt-2"
            />

            <p className="font-bold mt-3">
              Total: ₹
              {(
                Number(selected.ticket_price) *
                Number(tickets || 0)
              ).toFixed(2)}
            </p>

            <div className="flex gap-3 mt-6">
              <button
                onClick={() => setSelected(null)}
                disabled={booking}
                className="flex-1 border rounded-lg py-3 disabled:opacity-50"
              >
                Close
              </button>

              <button
                onClick={submitBooking}
                disabled={
                  booking ||
                  Number(tickets) < 1 ||
                  Number(tickets) > selected.available_seats ||
                  !Number.isInteger(Number(tickets))
                }
                className="flex-1 bg-violet-600 text-white rounded-lg py-3 disabled:opacity-40"
              >
                {booking ? "Creating checkout..." : "Proceed to checkout"}
              </button>
            </div>
          </div>
        </div>
      )}

      {checkout && (
        <div className="fixed inset-0 bg-slate-950/60 z-40 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl p-6 w-full max-w-md">
            <h3 className="text-xl font-bold">
              Complete your payment
            </h3>

            <p className="text-sm text-slate-500 mt-2">
              Booking #{checkout.booking.id}
            </p>

            <div className="bg-slate-50 rounded-xl p-4 mt-5 space-y-2">
              <div className="flex justify-between">
                <span>Tickets</span>
                <span>{checkout.booking.tickets}</span>
              </div>

              <div className="flex justify-between font-bold">
                <span>Total amount</span>
                <span>
                  ₹{Number(checkout.payment.amount).toFixed(2)}
                </span>
              </div>
            </div>

            <p className="text-xs text-amber-700 bg-amber-50 p-3 rounded-lg mt-4">
              Demo payment only. No real money will be charged.
            </p>

            <button
              onClick={() => handlePayment("success")}
              disabled={paymentLoading}
              className="w-full bg-violet-600 text-white rounded-lg py-3 mt-5 font-semibold disabled:opacity-50"
            >
              {paymentLoading
                ? "Processing..."
                : "Simulate successful payment"}
            </button>

            <button
              onClick={() => handlePayment("failure")}
              disabled={paymentLoading}
              className="w-full border rounded-lg py-3 mt-3 disabled:opacity-50"
            >
              Simulate failed payment
            </button>
          </div>
        </div>
      )}
    </main>
  );
}