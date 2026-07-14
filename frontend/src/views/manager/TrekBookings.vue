<template>
  <Navbar />
  <div class="container mt-4 mb-5">
    <!-- Back Button -->
    <button class="btn btn-outline-secondary mb-4 rounded-pill px-3" @click="$router.push('/manager_dashboard')">
      ← Back to Dashboard
    </button>

    <div class="mb-4">
      <h2 class="fw-bold text-dark">Bookings — {{ trekName }}</h2>
      <p class="text-muted">View all users who booked this trek</p>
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
    <div v-if="!loading && bookings.length === 0" class="text-center py-5 shadow-sm rounded bg-white my-4 border">
      <div class="mb-3 text-muted fs-1"></div>
      <h4 class="text-secondary fw-semibold">No Bookings Yet</h4>
      <p class="text-muted">No users have booked this trek yet.</p>
    </div>

    <!-- Bookings Table -->
    <div v-if="!loading && bookings.length > 0" class="card shadow-sm border-0 rounded-3">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0 text-nowrap">
          <thead class="bg-light text-secondary text-uppercase small">
            <tr>
              <th scope="col" class="ps-4 py-3">#</th>
              <th scope="col" class="py-3">User Name</th>
              <th scope="col" class="py-3">Email</th>
              <th scope="col" class="py-3">Booked On</th>
              <th scope="col" class="py-3">Status</th>
              <th scope="col" class="pe-4 py-3 text-end">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(b, index) in bookings" :key="b.id">
              <td class="ps-4 py-3 text-muted">{{ index + 1 }}</td>
              <td class="py-3 fw-bold text-dark">{{ b.user_name }}</td>
              <td class="py-3 text-muted">{{ b.user_email }}</td>
              <td class="py-3 text-muted">{{ b.booking_date }}</td>
              <td class="py-3">
                <span v-if="b.booking_status === 0" class="badge rounded-pill bg-danger text-white px-3 py-1">
                  Cancelled
                </span>
                <span v-else :class="statusClass(b.status)" class="badge rounded-pill text-capitalize px-3 py-1">
                  {{ b.status }}
                </span>
              </td>
              <td class="pe-4 py-3 text-end">
                <button v-if="b.booking_status === 1 && (b.trek_status === 'open' || b.trek_status === 'closed')" class="btn btn-outline-danger btn-sm rounded-pill px-3" @click="deleteBooking(b.id)">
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
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import api from '../../services/api';
import Navbar from '../../components/Navbar.vue';
import { useUserStore } from '../../stores/user';

const router = useRouter();
const route = useRoute();
const userStore = useUserStore();

const trekName = ref('');
const bookings = ref([]);
const loading = ref(true);
const error = ref(null);

const loadBookings = async () => {
  loading.value = true;
  error.value = null;
  try {
    const response = await api.get(`/api/manager/trek/${route.params.id}/bookings`);
    trekName.value = response.data.trek_name || '';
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

const deleteBooking = async (bookingId) => {
  if (!confirm("Are you sure you want to delete this booking?")) return;
  try {
    const response = await api.delete(`/api/booking/${bookingId}`);
    alert(response.data.message || 'Booking deleted successfully!');
    loadBookings();
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to delete booking.';
    alert(errorMsg);
  }
};

const statusClass = (status) => {
  const stat = (status || '').toLowerCase();
  if (stat === 'booked') return 'bg-primary text-white';
  if (stat === 'completed') return 'bg-success text-white';
  return 'bg-secondary text-white';
};

onMounted(() => {
  loadBookings();
});
</script>
