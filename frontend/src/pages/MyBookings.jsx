
import { useEffect, useState } from "react";
import { cancelBooking, getMyBookings } from "../services/api";
import { CheckCircle, XCircle, X, AlertTriangle } from "lucide-react";

export default function MyBookings() {
  const [items, setItems] = useState([]);
  const [message, setMessage] = useState(null);
  const [cancelTarget, setCancelTarget] = useState(null);
  const [cancelling, setCancelling] = useState(false);

  async function load() {
    const { data } = await getMyBookings();
    setItems(data);
  }

  useEffect(() => {
    load().catch(() =>
      setMessage({
        type: "error",
        text: "Unable to load bookings.",
      })
    );
  }, []);

  async function confirmCancellation() {
    if (!cancelTarget || cancelling) return;

    setCancelling(true);
    setMessage(null);

    try {
      await cancelBooking(cancelTarget.id);

      setCancelTarget(null);

      setMessage({
        type: "success",
        text: "Booking cancelled successfully. Your seats have been returned.",
      });

      await load().catch(() => {});
    } catch (error) {
      setMessage({
        type: "error",
        text:
          error.response?.data?.detail ||
          "Cancellation failed. Please try again.",
      });
    } finally {
      setCancelling(false);
    }
  }

  return (
    <main className="max-w-5xl mx-auto px-5 py-10">
      <h1 className="text-3xl font-black">My bookings</h1>
      <p className="text-slate-500 mt-2">
        Your tickets and booking history.
      </p>

      {message && (
        <div
          role="status"
          aria-live="polite"
          className={`mt-5 p-4 rounded-xl border flex items-start justify-between gap-3 ${
            message.type === "success"
              ? "bg-emerald-50 border-emerald-200 text-emerald-800"
              : "bg-red-50 border-red-200 text-red-700"
          }`}
        >
          <div className="flex items-start gap-3">
            {message.type === "success" ? (
              <CheckCircle className="shrink-0 mt-0.5" size={21} />
            ) : (
              <XCircle className="shrink-0 mt-0.5" size={21} />
            )}
            <p className="text-sm font-semibold">{message.text}</p>
          </div>

          <button
            onClick={() => setMessage(null)}
            aria-label="Dismiss notification"
          >
            <X size={18} />
          </button>
        </div>
      )}

      <div className="space-y-4 mt-7">
        {items.map((b) => (
          <article
            key={b.id}
            className="bg-white border rounded-xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-4"
          >
            <div>
              <h2 className="font-bold text-lg">{b.event_name}</h2>

              <p className="text-sm text-slate-500">
                {b.venue} · {new Date(b.event_datetime).toLocaleString()}
              </p>

              <p className="text-sm mt-2">
                {b.tickets} ticket(s) · ₹{Number(b.total_price).toFixed(2)}
              </p>
            </div>

            <div className="flex items-center gap-3">
              <span
                className={`text-xs font-bold uppercase ${
                  b.status === "confirmed"
                    ? "text-emerald-700"
                    : "text-slate-500"
                }`}
              >
                {b.status}
              </span>

              {b.status === "confirmed" &&
                new Date(b.event_datetime) > new Date() && (
                  <button
                    onClick={() => setCancelTarget(b)}
                    className="border border-red-200 text-red-600 hover:bg-red-50 rounded-lg px-4 py-2 text-sm font-semibold"
                  >
                    Cancel
                  </button>
                )}
            </div>
          </article>
        ))}
      </div>

      {!items.length && (
        <p className="bg-white border rounded-xl p-8 mt-6 text-slate-500">
          You have no bookings yet.
        </p>
      )}

      {cancelTarget && (
        <div className="fixed inset-0 bg-slate-950/60 z-40 flex items-center justify-center p-4">
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="cancel-title"
            className="bg-white rounded-2xl p-6 w-full max-w-md shadow-xl"
          >
            <div className="flex items-center gap-3">
              <div className="bg-red-100 text-red-600 rounded-full p-3">
                <AlertTriangle size={24} />
              </div>

              <h2 id="cancel-title" className="text-xl font-bold">
                Cancel booking?
              </h2>
            </div>

            <p className="text-slate-600 mt-4">
              Are you sure you want to cancel your booking for{" "}
              <strong>{cancelTarget.event_name}</strong>?
            </p>

            <p className="text-sm text-slate-500 mt-2">
              This action cannot be undone.
            </p>

            <div className="flex gap-3 mt-7">
              <button
                onClick={() => setCancelTarget(null)}
                disabled={cancelling}
                className="flex-1 border rounded-lg py-3 font-semibold disabled:opacity-50"
              >
                Keep booking
              </button>

              <button
                onClick={confirmCancellation}
                disabled={cancelling}
                className="flex-1 bg-red-600 hover:bg-red-700 text-white rounded-lg py-3 font-semibold disabled:opacity-50"
              >
                {cancelling ? "Cancelling..." : "Yes, cancel booking"}
              </button>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
