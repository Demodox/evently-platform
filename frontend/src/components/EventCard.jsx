import { CalendarDays, MapPin, Ticket } from "lucide-react";

export default function EventCard({ event, onBook }) {
  const started = new Date(event.event_datetime) <= new Date();
  const soldOut = event.available_seats <= 0;
  return (
    <article className="bg-white rounded-2xl overflow-hidden border border-slate-200 shadow-sm hover:shadow-md transition">
      <div className="h-36 bg-gradient-to-br from-violet-700 via-indigo-600 to-slate-900 p-5 flex items-end">
        <span className="text-white/80 text-xs uppercase tracking-[.2em] font-bold">{event.category}</span>
      </div>
      <div className="p-5">
        <h3 className="font-bold text-lg text-slate-900">{event.name}</h3>
        <p className="text-sm text-slate-500 mt-2 flex gap-2"><MapPin size={16}/>{event.venue}</p>
        <p className="text-sm text-slate-500 mt-2 flex gap-2"><CalendarDays size={16}/>{new Date(event.event_datetime).toLocaleString()}</p>
        <div className="flex items-center justify-between mt-5">
          <div><p className="font-extrabold text-xl">₹{Number(event.ticket_price).toFixed(2)}</p><p className="text-xs text-slate-500">{event.available_seats} seats left</p></div>
          <button disabled={started || soldOut} onClick={() => onBook(event)} className="bg-violet-600 hover:bg-violet-700 disabled:bg-slate-300 text-white rounded-lg px-4 py-2 text-sm font-semibold">
            {started ? "Started" : soldOut ? "Sold out" : "Book"}
          </button>
        </div>
      </div>
    </article>
  );
}
