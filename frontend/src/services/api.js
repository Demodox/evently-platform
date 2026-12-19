import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export const getEvents = (params = {}) => api.get("/api/events", { params });
export const searchEvents = (params = {}) => api.get("/api/events/search", { params });
export const register = (payload) => api.post("/api/auth/register", payload);
export const login = (payload) => {
  const formData = new URLSearchParams();

  formData.append("username", payload.email);
  formData.append("password", payload.password);

  return api.post("/api/auth/login", formData, {
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
  });
};
export const bookEvent = (id, tickets) => {
  const idempotencyKey = crypto.randomUUID();

  return api.post(
    `/api/events/${id}/book`,
    { tickets },
    {
      headers: {
        "Idempotency-Key": idempotencyKey,
      },
    }
  );
};

export const createCheckout = (id, tickets) => {
  const idempotencyKey = crypto.randomUUID();

  return api.post(
    `/api/events/${id}/checkout`,
    { tickets },
    {
      headers: {
        "Idempotency-Key": idempotencyKey,
      },
    }
  );
};

export const processMockPayment = (paymentId, outcome) =>
  api.post(`/api/payments/${paymentId}/process`, { outcome });

export const getMyBookings = () => api.get("/api/bookings/me");
export const cancelBooking = (id) => api.post(`/api/bookings/${id}/cancel`);
export const createEvent = (payload) => api.post("/api/events", payload);
export const updateEvent = (id, payload) => api.put(`/api/events/${id}`, payload);
export const deleteEvent = (id) => api.delete(`/api/events/${id}`);
export const addSeats = (id, seats) => api.post(`/api/events/${id}/add-seats`, { seats });
export const getCategories = () => api.get("/api/categories");

export const createCategory = (payload) =>
  api.post("/api/categories", payload);

export const deleteCategory = (id) =>
  api.delete(`/api/categories/${id}`);

export default api;
