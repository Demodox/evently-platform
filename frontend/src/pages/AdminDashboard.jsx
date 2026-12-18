
import { useEffect, useState } from "react";
import {
  createEvent,
  getEvents,
  addSeats,
  updateEvent,
  getCategories,
  createCategory,
  deleteCategory,
} from "../services/api";

const initial = {
  event_code: "",
  name: "",
  venue: "",
  category: "",
  event_datetime: "",
  ticket_price: "",
  total_seats: 50,
  available_seats: 50,
};

function toLocalDateTime(value) {
  const date = new Date(value);
  const offset = date.getTimezoneOffset() * 60000;
  return new Date(date.getTime() - offset).toISOString().slice(0, 16);
}

export default function AdminDashboard() {
  const [form, setForm] = useState(initial);
  const [events, setEvents] = useState([]);
  const [categories, setCategories] = useState([]);
  const [newCategory, setNewCategory] = useState("");
  const [editingId, setEditingId] = useState(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function load() {
    const [eventResponse, categoryResponse] = await Promise.all([
      getEvents(),
      getCategories(),
    ]);

    setEvents(eventResponse.data);
    setCategories(categoryResponse.data);
  }

  useEffect(() => {
    load().catch(() => setMessage("Could not load dashboard data."));
  }, []);

  function change(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleCreateCategory(e) {
    e.preventDefault();

    if (!newCategory.trim()) {
      setMessage("Please enter a category name.");
      return;
    }

    setLoading(true);
    setMessage("");

    try {
      const { data } = await createCategory({
        name: newCategory.trim(),
      });

      await load();

      setForm((previous) => ({
        ...previous,
        category: data.name,
      }));

      setNewCategory("");
      setMessage(`Category "${data.name}" created successfully.`);
    } catch (err) {
      setMessage(
        err.response?.data?.detail || "Could not create category."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleDeleteCategory(category) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${category.name}"?`
    );

    if (!confirmed) return;

    setMessage("");

    try {
      await deleteCategory(category.id);

      if (form.category === category.name) {
        setForm((previous) => ({
          ...previous,
          category: "",
        }));
      }

      await load();
      setMessage(`Category "${category.name}" deleted successfully.`);
    } catch (err) {
      setMessage(
        err.response?.data?.detail || "Could not delete category."
      );
    }
  }

  async function submit(e) {
    e.preventDefault();

    if (!form.category) {
      setMessage("Please select a category first.");
      return;
    }

    setLoading(true);
    setMessage("");

    try {
      const payload = {
        ...form,
        ticket_price: String(form.ticket_price),
        total_seats: Number(form.total_seats),
        available_seats: Number(form.available_seats),
        event_datetime: new Date(form.event_datetime).toISOString(),
      };

      await createEvent(payload);

      setMessage("Event created successfully.");
      setForm({
        ...initial,
        category: categories[0]?.name || "",
      });

      await load();
    } catch (err) {
      setMessage(
        err.response?.data?.detail || "Could not create event."
      );
    } finally {
      setLoading(false);
    }
  }

  function startEditing(event) {
    setEditingId(event.id);

    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      event_datetime: toLocalDateTime(event.event_datetime),
      ticket_price: event.ticket_price,
      total_seats: event.total_seats,
      available_seats: event.available_seats,
    });

    setMessage("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function saveChanges(e) {
    e.preventDefault();

    if (!form.category) {
      setMessage("Please select a category first.");
      return;
    }

    setLoading(true);
    setMessage("");

    try {
      const payload = {
        name: form.name,
        venue: form.venue,
        category: form.category,
        ticket_price: String(form.ticket_price),
        event_datetime: new Date(form.event_datetime).toISOString(),
        total_seats: Number(form.total_seats),
      };

      await updateEvent(editingId, payload);

      setMessage("Event updated successfully.");
      setEditingId(null);

      setForm({
        ...initial,
        category: categories[0]?.name || "",
      });

      await load();
    } catch (err) {
      setMessage(
        err.response?.data?.detail || "Could not update event."
      );
    } finally {
      setLoading(false);
    }
  }

  function cancelEditing() {
    setEditingId(null);

    setForm({
      ...initial,
      category: categories[0]?.name || "",
    });

    setMessage("");
  }

  async function seats(id) {
    const value = window.prompt(
      "How many additional seats should be added?"
    );

    if (value === null || value.trim() === "") return;

    const count = Number(value);

    if (!Number.isInteger(count) || count <= 0) {
      setMessage("Please enter a valid positive number of seats.");
      return;
    }

    try {
      await addSeats(id, count);
      setMessage(`${count} seats added successfully.`);
      await load();
    } catch (err) {
      setMessage(
        err.response?.data?.detail || "Could not add seats."
      );
    }
  }

  async function reduceSeats(id) {
    const value = window.prompt("How many seats should be reduced?");

    if (value === null || value.trim() === "") return;

    const count = Number(value);

    if (!Number.isInteger(count) || count <= 0) {
      setMessage("Please enter a valid positive number.");
      return;
    }

    try {
      const event = events.find((e) => e.id === id);

      if (!event) return;

      if (count > event.available_seats) {
        setMessage(
          `Cannot reduce ${count} seats. Only ${event.available_seats} unbooked seats are available.`
        );
        return;
      }

      await updateEvent(id, {
        total_seats: event.total_seats - count,
      });

      setMessage(`${count} seats reduced successfully.`);
      await load();
    } catch (err) {
      setMessage(
        err.response?.data?.detail || "Could not reduce seats."
      );
    }
  }

  return (
    <main className="max-w-6xl mx-auto px-5 py-10">
      <h1 className="text-3xl font-black">Admin Dashboard</h1>

      <p className="text-slate-500 mt-2">
        Manage categories, events and ticket inventory.
      </p>

      {message && (
        <p
          role="status"
          className="mt-4 rounded-lg bg-violet-50 text-violet-700 p-3"
        >
          {message}
        </p>
      )}

      {/* CATEGORY MANAGEMENT */}
      <section className="bg-white border rounded-2xl p-6 mt-7">
        <h2 className="text-xl font-bold mb-4">
          Manage Categories
        </h2>

        <form
          onSubmit={handleCreateCategory}
          className="flex flex-col sm:flex-row gap-3"
        >
          <input
            required
            minLength={2}
            maxLength={50}
            value={newCategory}
            onChange={(e) => setNewCategory(e.target.value)}
            placeholder="Enter category name, e.g. Comedy"
            className="flex-1 border rounded-lg p-3"
          />

          <button
            disabled={loading}
            className="bg-violet-600 text-white rounded-lg px-6 py-3 font-bold disabled:opacity-50"
          >
            Add Category
          </button>
        </form>

        <div className="flex flex-wrap gap-3 mt-5">
          {categories.map((category) => (
            <div
              key={category.id}
              className="flex items-center gap-3 border rounded-lg px-4 py-2"
            >
              <span className="font-semibold">
                {category.name}
              </span>

              <button
                type="button"
                onClick={() => handleDeleteCategory(category)}
                className="text-red-600 text-sm font-semibold"
              >
                Delete
              </button>
            </div>
          ))}

          {categories.length === 0 && (
            <p className="text-slate-500">
              No categories yet. Add your first category above.
            </p>
          )}
        </div>
      </section>

      {/* EVENT FORM */}
      <form
        onSubmit={editingId ? saveChanges : submit}
        className="bg-white border rounded-2xl p-6 mt-7 grid md:grid-cols-2 gap-4"
      >
        <h2 className="md:col-span-2 text-xl font-bold">
          {editingId ? "Edit Event" : "Create Event"}
        </h2>

        {!editingId && (
          <label className="text-sm font-semibold">
            Event code
            <input
              required
              name="event_code"
              value={form.event_code}
              onChange={change}
              className="block w-full border rounded-lg p-3 mt-1"
            />
          </label>
        )}

        {[
          ["name", "Event name"],
          ["venue", "Venue"],
          ["ticket_price", "Ticket price"],
        ].map(([name, label]) => (
          <label key={name} className="text-sm font-semibold">
            {label}
            <input
              required
              name={name}
              value={form[name]}
              onChange={change}
              type={name === "ticket_price" ? "number" : "text"}
              min={name === "ticket_price" ? "0" : undefined}
              step={name === "ticket_price" ? "0.01" : undefined}
              className="block w-full border rounded-lg p-3 mt-1"
            />
          </label>
        ))}

        <label className="text-sm font-semibold">
          Category

          <select
            required
            name="category"
            value={form.category}
            onChange={change}
            disabled={categories.length === 0}
            className="block w-full border rounded-lg p-3 mt-1 bg-white"
          >
            <option value="">Select a category</option>

            {categories.map((category) => (
              <option key={category.id} value={category.name}>
                {category.name}
              </option>
            ))}
          </select>

          {categories.length === 0 && (
            <span className="text-red-600 text-xs block mt-1">
              Add a category before creating an event.
            </span>
          )}
        </label>

        <label className="text-sm font-semibold">
          Event date/time
          <input
            required
            type="datetime-local"
            name="event_datetime"
            value={form.event_datetime}
            onChange={change}
            className="block w-full border rounded-lg p-3 mt-1"
          />
        </label>

        {!editingId && (
          <>
            <label className="text-sm font-semibold">
              Total seats
              <input
                required
                type="number"
                min="1"
                name="total_seats"
                value={form.total_seats}
                onChange={change}
                className="block w-full border rounded-lg p-3 mt-1"
              />
            </label>

            <label className="text-sm font-semibold">
              Available seats
              <input
                required
                type="number"
                min="0"
                name="available_seats"
                value={form.available_seats}
                onChange={change}
                className="block w-full border rounded-lg p-3 mt-1"
              />
            </label>
          </>
        )}

        <div className="md:col-span-2 flex flex-wrap gap-3">
          <button
            disabled={loading || categories.length === 0}
            className="flex-1 bg-violet-600 text-white rounded-lg p-3 font-bold disabled:opacity-50"
          >
            {loading
              ? "Please wait..."
              : editingId
                ? "Save Changes"
                : "Create Event"}
          </button>

          {editingId && (
            <button
              type="button"
              onClick={cancelEditing}
              className="border rounded-lg px-5 py-3 font-semibold"
            >
              Cancel
            </button>
          )}
        </div>
      </form>

      {/* EVENT LIST */}
      <h2 className="text-xl font-bold mt-10 mb-4">
        Manage Events
      </h2>

      <div className="space-y-3">
        {events.map((event) => (
          <div
            key={event.id}
            className="bg-white border rounded-xl p-4 flex flex-col md:flex-row md:justify-between md:items-center gap-4"
          >
            <div>
              <p className="font-bold">{event.name}</p>

              <p className="text-sm text-slate-500">
                {event.event_code} · {event.category} · {event.venue}
              </p>

              <p className="text-sm text-slate-500 mt-1">
                {event.available_seats}/{event.total_seats} seats available
              </p>
            </div>

            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => startEditing(event)}
                className="border border-violet-300 text-violet-700 rounded-lg px-3 py-2 text-sm font-semibold"
              >
                Edit
              </button>

              <button
                onClick={() => seats(event.id)}
                className="border border-green-300 text-green-700 rounded-lg px-3 py-2 text-sm font-semibold"
              >
                Add Seats
              </button>

              <button
                onClick={() => reduceSeats(event.id)}
                disabled={event.available_seats === 0}
                className="border border-red-300 text-red-700 rounded-lg px-3 py-2 text-sm font-semibold disabled:opacity-40"
              >
                Reduce Seats
              </button>
            </div>
          </div>
        ))}

        {events.length === 0 && (
          <p className="text-slate-500">
            No upcoming events found.
          </p>
        )}
      </div>
    </main>
  );
}
