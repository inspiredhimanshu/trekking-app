<template>
    <Navbar />
    <div class="container mt-4" v-if="role && role.toLowerCase() === 'admin'">
      <div class="mb-4">
        <h2 class="fw-bold text-dark">All Bookings</h2>
        <p class="text-muted">View all booking records and trekking history</p>
      </div>

      <!-- Error -->
      <div v-if="error" class="alert alert-danger shadow-sm" role="alert">
        {{ error }}
      </div>

      <!-- Loading -->
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
      </div>

      <!-- Empty -->
      <div
        v-if="bookings.length === 0 && !loading"
        class="text-center py-5 shadow-sm rounded bg-white my-4 border border-light"
      >
        <div class="mb-3 text-muted fs-1">Bookings</div>
        <h4 class="text-secondary fw-semibold">No Bookings Found</h4>
        <p class="text-muted">No bookings have been made yet.</p>
      </div>

      <!-- Bookings Table -->
      <div
        v-if="bookings.length > 0 && !loading"
        class="card shadow-sm border-0 rounded-3 mb-5"
      >
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0 text-nowrap">
            <thead class="bg-light text-secondary text-uppercase small">
              <tr>
                <th scope="col" class="ps-4 py-3">Booking ID</th>
                <th scope="col" class="py-3">User</th>
                <th scope="col" class="py-3">Trek</th>
                <th scope="col" class="py-3">Location</th>
                <th scope="col" class="py-3">Trek Dates</th>
                <th scope="col" class="py-3">Booked On</th>
                <th scope="col" class="py-3">Status</th>
                <th scope="col" class="pe-4 py-3 text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookings" :key="b.id">
                <td class="ps-4 py-3 text-muted">{{ b.id }}</td>
                <td class="py-3">
                  <div class="fw-bold text-dark">{{ b.user_name }}</div>
                  <div class="text-muted small">{{ b.user_email }}</div>
                </td>
                <td class="py-3">
                  <span class="fw-semibold text-dark">{{ b.trek_name }}</span>
                </td>
                <td class="py-3">
                  <span class="text-muted">{{ b.trek_location }}</span>
                </td>
                <td class="py-3 small">
                  <div>Start: {{ formatDate(b.trek_start_date) }}</div>
                  <div>End: {{ formatDate(b.trek_end_date) }}</div>
                </td>
                <td class="py-3">
                  <span class="text-muted">{{ b.booking_date }}</span>
                </td>
                <td class="py-3">
                  <span
                    v-if="b.booking_status === 0"
                    class="badge rounded-pill bg-danger text-white px-3 py-1"
                  >
                    Cancelled
                  </span>
                  <span
                    v-else
                    :class="statusClass(b.status)"
                    class="badge rounded-pill text-capitalize px-3 py-1"
                  >
                    {{ b.status }}
                  </span>
                </td>
                <td class="pe-4 py-3 text-end">
                  <button
                    v-if="b.booking_status === 1 && (b.trek_status === 'open' || b.trek_status === 'closed')"
                    class="btn btn-outline-danger btn-sm rounded-pill px-3"
                    @click="deleteBooking(b.id)"
                  >
                    Cancel Booking
                  </button>
                  <span v-else class="text-muted small">No Actions</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { useRouter } from "vue-router";
import api from "../../services/api";
import Navbar from "../../components/Navbar.vue";
import { useUserStore } from "../../stores/user";

const router = useRouter();
const userStore = useUserStore();
const role = computed(() => userStore.role);

const bookings = ref([]);
const loading = ref(true);
const error = ref(null);

const loadBookings = async () => {
  loading.value = true;
  error.value = null;
  try {
    const response = await api.get("/api/admin/bookings");
    bookings.value = response.data.bookings || [];
  } catch (err) {
    const errorMsg = err.response?.data?.message || "Failed to load bookings.";
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push("/");
    }
  } finally {
    loading.value = false;
  }
};

const deleteBooking = async (bookingId) => {
  if (!confirm("Are you sure you want to delete this booking?")) return;
  try {
    const response = await api.delete(`/api/booking/${bookingId}`);
    alert(response.data.message || "Booking deleted successfully!");
    loadBookings();
  } catch (err) {
    const errorMsg = err.response?.data?.message || "Failed to delete booking.";
    alert(errorMsg);
  }
};

const formatDate = (dateStr) => {
  if (!dateStr) return "-";
  const date = new Date(dateStr);
  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
};

const statusClass = (status) => {
  const stat = (status || "").toLowerCase();
  if (stat === "booked") return "bg-primary text-white";
  if (stat === "completed") return "bg-success text-white";
  if (stat === "cancelled") return "bg-danger text-white";
  return "bg-secondary text-white";
};

onMounted(() => {
  if (role.value?.toLowerCase() !== "admin") {
    router.push("/");
  } else {
    loadBookings();
  }
});
</script>
