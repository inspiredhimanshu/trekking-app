<template>
  <Navbar />
  <div class="container mt-4">
    <div class="mb-4 d-flex justify-content-between align-items-center">
      <div>
        <h2 class="fw-bold text-dark header-title">My Bookings</h2>
        <p class="text-muted">Your trekking history and upcoming adventures</p>
      </div>
      <div class="d-flex gap-2">
        <button class="btn btn-outline-primary rounded-pill px-4" @click="downloadExport">
          <i class="bi bi-download me-2"></i> Download Latest
        </button>
        <button class="btn btn-success rounded-pill px-4" @click="exportCSV" :disabled="exporting">
          <span v-if="exporting" class="spinner-border spinner-border-sm me-2"></span>
          <i v-else class="bi bi-file-earmark-spreadsheet me-2"></i>
          Export History
        </button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert alert-danger shadow-sm" role="alert">
      {{ error }}
    </div>

    <!-- Empty State -->
    <div v-if="bookings.length === 0 && !loading" class="text-center py-5 shadow-sm rounded bg-white my-4 border border-light">
      <h4 class="text-secondary fw-semibold">No Bookings Yet</h4>
      <p class="text-muted">Start exploring treks and book your first adventure!</p>
      <router-link to="/user_dashboard" class="btn btn-primary rounded-pill px-4 mt-2">
        Browse Treks
      </router-link>
    </div>

    <!-- Bookings Table -->
    <div v-if="bookings.length > 0 && !loading" class="card shadow-sm border-0 rounded-3 mb-5">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0 text-nowrap">
          <thead class="bg-light text-secondary font-weight-bold text-uppercase fs-7">
            <tr>
              <th scope="col" class="ps-4 py-3">Trek Name</th>
              <th scope="col" class="py-3">Location</th>
              <th scope="col" class="py-3">Difficulty</th>
              <th scope="col" class="py-3">Duration</th>
              <th scope="col" class="py-3">Trek Dates</th>
              <th scope="col" class="py-3">Booked On</th>
              <th scope="col" class="py-3">Booking Status</th>
              <th scope="col" class="pe-4 py-3 text-end">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="booking in bookings" :key="booking.id" class="booking-row">
              <td class="ps-4 py-3">
                <span class="fw-bold text-dark fs-6">{{ booking.trek_name }}</span>
              </td>
              <td class="py-3">
                <span class="text-muted">{{ booking.trek_location }}</span>
              </td>
              <td class="py-3">
                <span :class="difficultyClass(booking.trek_difficulty)" class="badge rounded-pill text-capitalize px-3 py-1">
                  {{ booking.trek_difficulty }}
                </span>
              </td>
              <td class="py-3">
                <span class="fw-semibold">{{ booking.trek_duration }} Days</span>
              </td>
              <td class="py-3 text-muted fs-7">
                <div>Start: {{ formatDate(booking.trek_start_date) }}</div>
                <div>End: {{ formatDate(booking.trek_end_date) }}</div>
              </td>
              <td class="py-3">
                <span class="text-muted">{{ formatDateTime(booking.booking_date) }}</span>
              </td>
              <td class="py-3">
                <span v-if="booking.booking_status === 0" class="badge rounded-pill bg-danger text-white px-3 py-1">
                  Cancelled
                </span>
                <span v-else :class="bookingStatusClass(booking.status)" class="badge rounded-pill text-capitalize px-3 py-1">
                  {{ booking.status }}
                </span>
              </td>
              <td class="pe-4 py-3 text-end">
                <button
                  v-if="booking.booking_status === 1 && booking.trek_status.toLowerCase() !== 'done'"
                  class="btn btn-outline-danger btn-sm px-3 rounded-pill me-2"
                  @click="cancelBooking(booking.id)"
                >
                  Cancel Booking
                </button>
                <router-link :to="'/user/trek/' + booking.trek_id" class="btn btn-outline-primary btn-sm px-3 rounded-pill view-btn">
                  View Trek
                </router-link>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '../../services/api';
import Navbar from '../../components/Navbar.vue';
import { useUserStore } from '../../stores/user';

const router = useRouter();
const userStore = useUserStore();

const bookings = ref([]);
const loading = ref(true);
const error = ref(null);
const exporting = ref(false);

const downloadExport = async () => {
  try {
    const response = await api.get('/api/user/export/download', { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `bookings_export.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  } catch (err) {
    alert("No export found or export is not ready yet. Please click 'Export History' first.");
  }
};
const exportCSV = async () => {
  exporting.value = true;
  try {
    const response = await api.post('/api/user/export');
    alert(response.data.message || "Export started in the background. You'll receive a notification when it's done.");
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to start export.';
    alert(errorMsg);
  } finally {
    exporting.value = false;
  }
};

const loadBookings = async () => {
  loading.value = true;
  error.value = null;
  try {
    const response = await api.get('/api/user/bookings');
    bookings.value = response.data.bookings || [];
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to load bookings.';
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push('/');
    }
  } finally {
    loading.value = false;
  }
};

const cancelBooking = async (bookingId) => {
  if (!confirm("Are you sure you want to cancel your booking?")) return;
  try {
    const response = await api.put(`/api/user/booking/${bookingId}/cancel`);
    alert(response.data.message || "Booking cancelled successfully!");
    loadBookings();
  } catch (err) {
    const errorMsg = err.response?.data?.message || "Failed to cancel booking.";
    alert(errorMsg);
  }
};

const formatDate = (dateStr) => {
  if (!dateStr) return '-';
  const date = new Date(dateStr);
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
};

const formatDateTime = (dateStr) => {
  if (!dateStr) return '-';
  return dateStr;
};

const difficultyClass = (level) => {
  const lvl = (level || '').toLowerCase();
  if (lvl === 'easy') return 'bg-success-subtle text-success border border-success-subtle';
  if (lvl === 'medium' || lvl === 'moderate') return 'bg-warning-subtle text-warning-emphasis border border-warning-subtle';
  if (lvl === 'hard' || lvl === 'difficult') return 'bg-danger-subtle text-danger border border-danger-subtle';
  return 'bg-secondary-subtle text-secondary';
};

const bookingStatusClass = (status) => {
  const stat = (status || '').toLowerCase();
  if (stat === 'booked') return 'bg-primary text-white';
  if (stat === 'completed') return 'bg-success text-white';
  if (stat === 'cancelled') return 'bg-danger text-white';
  return 'bg-secondary text-white';
};

onMounted(() => {
  loadBookings();
});
</script>

<style scoped>
.header-title {
  font-family: 'Outfit', 'Inter', sans-serif;
  letter-spacing: -0.5px;
}

.booking-row {
  transition: background-color 0.2s ease;
}

.booking-row:hover {
  background-color: rgba(248, 249, 250, 0.8) !important;
}

.view-btn {
  transition: all 0.2s ease-in-out;
}

.view-btn:hover {
  transform: translateY(-1px);
}

.fs-7 {
  font-size: 0.8rem;
}
</style>
