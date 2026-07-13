<template>
  <Navbar />
    <div
      class="container mt-4 mb-5"
      v-if="role && role.toLowerCase() === 'admin'"
    >
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="fw-bold text-dark mb-0">Admin Dashboard</h2>
        <button class="btn btn-outline-primary shadow-sm" @click="downloadReport">
          <i class="bi bi-file-earmark-pdf me-2"></i> Download Monthly Report
        </button>
      </div>
      <!-- Loading -->
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
      </div>

      <template v-if="!loading">
        <!-- Row 1: Primary Summary Cards -->
        <div class="row g-3 mb-4">
          <div class="col-md-3">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-body text-center p-4">
                <h5 class="fw-bold text-secondary mb-1">Users</h5>
                <h3 class="fw-bold text-primary mb-0">
                  {{ stats.total_users }}
                </h3>
                <p class="text-muted mb-2">Total Users</p>
                <div class="d-flex justify-content-center gap-3">
                  <span class="badge bg-success-subtle text-success px-2 py-1"
                    >{{ stats.active_users }} Active</span
                  >
                  <span class="badge bg-danger-subtle text-danger px-2 py-1"
                    >{{ stats.blacklisted_users }} Blocked</span
                  >
                </div>
                <router-link
                  to="/admin/users"
                  class="btn btn-outline-primary btn-sm mt-3 rounded-pill px-3"
                  >Manage</router-link
                >
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-body text-center p-4">
                <h5 class="fw-bold text-secondary mb-1">Staff</h5>
                <h3 class="fw-bold text-primary mb-0">
                  {{ stats.total_staff }}
                </h3>
                <p class="text-muted mb-2">Total Staff</p>
                <div class="d-flex justify-content-center gap-2 flex-wrap">
                  <span class="badge bg-primary-subtle text-primary px-2 py-1"
                    >{{ stats.assigned_staff }} Assigned</span
                  >
                  <span
                    class="badge bg-secondary-subtle text-secondary px-2 py-1"
                    >{{ stats.unassigned_staff }} Free</span
                  >
                  <span class="badge bg-danger-subtle text-danger px-2 py-1"
                    >{{ stats.blacklisted_staff }} Blocked</span
                  >
                </div>
                <router-link
                  to="/admin/staffs"
                  class="btn btn-outline-primary btn-sm mt-3 rounded-pill px-3"
                  >Manage</router-link
                >
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-body text-center p-4">
                <h5 class="fw-bold text-secondary mb-1">Treks</h5>
                <h3 class="fw-bold text-primary mb-0">
                  {{ stats.total_treks }}
                </h3>
                <p class="text-muted mb-2">Total Treks</p>
                <router-link
                  to="/admin/treks"
                  class="btn btn-outline-primary btn-sm mt-3 rounded-pill px-3"
                  >Manage</router-link
                >
              </div>
            </div>
          </div>
          <div class="col-md-3">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-body text-center p-4">
                <h5 class="fw-bold text-secondary mb-1">Bookings</h5>
                <h3 class="fw-bold text-primary mb-0">
                  {{ stats.total_bookings }}
                </h3>
                <p class="text-muted mb-2">Total Bookings</p>
                <div class="d-flex justify-content-center gap-3">
                  <span class="badge bg-primary-subtle text-primary px-2 py-1"
                    >{{ stats.booked_count }} Booked</span
                  >
                  <span class="badge bg-success-subtle text-success px-2 py-1"
                    >{{ stats.completed_count }} Done</span
                  >
                </div>
                <router-link
                  to="/admin/bookings"
                  class="btn btn-outline-primary btn-sm mt-3 rounded-pill px-3"
                  >Manage</router-link
                >
              </div>
            </div>
          </div>
        </div>

        <!-- Row 2: Trek Status Breakdown -->
        <div class="row g-3 mb-4">
          <div class="col-12">
            <div class="card border-0 shadow-sm">
              <div class="card-body p-4">
                <h5 class="fw-bold text-dark mb-3">Trek Status Breakdown</h5>
                <div class="row g-3">
                  <div class="col">
                    <div class="text-center p-3 bg-light rounded">
                      <div class="fw-bold fs-4 text-secondary">
                        {{ trekStatus.inactive }}
                      </div>
                      <div class="text-muted small">Upcoming</div>
                    </div>
                  </div>
                  <div class="col">
                    <div class="text-center p-3 bg-light rounded">
                      <div class="fw-bold fs-4 text-success">
                        {{ trekStatus.open }}
                      </div>
                      <div class="text-muted small">Open</div>
                    </div>
                  </div>
                  <div class="col">
                    <div class="text-center p-3 bg-light rounded">
                      <div class="fw-bold fs-4 text-warning">
                        {{ trekStatus.closed }}
                      </div>
                      <div class="text-muted small">Closed</div>
                    </div>
                  </div>
                  <div class="col">
                    <div class="text-center p-3 bg-light rounded">
                      <div class="fw-bold fs-4 text-primary">
                        {{ trekStatus.active }}
                      </div>
                      <div class="text-muted small">Active (Live)</div>
                    </div>
                  </div>
                  <div class="col">
                    <div class="text-center p-3 bg-light rounded">
                      <div class="fw-bold fs-4 text-info">
                        {{ trekStatus.done }}
                      </div>
                      <div class="text-muted small">Completed</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Row 3: Top Booked Treks -->
        <div class="row g-3 mb-4">
          <div class="col-12">
            <div class="card border-0 shadow-sm h-100">
              <div class="card-body p-4">
                <h5 class="fw-bold text-dark mb-3">Top Booked Treks</h5>
                <div
                  v-if="
                    stats.top_booked_treks && stats.top_booked_treks.length > 0
                  "
                >
                  <div
                    v-for="(trek, index) in stats.top_booked_treks"
                    :key="trek.id"
                    class="d-flex align-items-center justify-content-between py-2"
                    :class="{
                      'border-bottom':
                        index < stats.top_booked_treks.length - 1,
                    }"
                  >
                    <div class="d-flex align-items-center">
                      <span
                        class="badge bg-light text-dark border mx-1 me-3 fs-6 fw-bold"
                        style="width: 30px"
                        >{{ index + 1 }}</span
                      >
                      <div>
                        <span class="fw-semibold text-dark">{{
                          trek.trek_name
                        }}</span>
                        <div class="text-muted small">{{ trek.location }}</div>
                      </div>
                    </div>
                    <div class="text-end">
                      <span class="fw-bold text-primary">{{
                        trek.booking_count
                      }}</span>
                      <span class="text-muted small"> bookings</span>
                    </div>
                  </div>
                </div>
                <div v-else class="text-center py-4 text-muted">
                  <p>No bookings yet</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Row 4: Low Availability Treks -->
        <div
          class="row g-3 mb-4"
          v-if="
            stats.low_availability_treks &&
            stats.low_availability_treks.length > 0
          "
        >
          <div class="col-12">
            <div
              class="card border-0 shadow-sm border-start border-warning border-3"
            >
              <div class="card-body p-4">
                <h5 class="fw-bold text-dark mb-3">
                  Low Availability Treks
                  <span class="text-muted small fw-normal"
                    >(5 slots or fewer remaining)</span
                  >
                </h5>
                <div class="table-responsive">
                  <table class="table table-hover align-middle mb-0">
                    <thead class="bg-light text-secondary text-uppercase small">
                      <tr>
                        <th class="py-2 ps-3">Trek Name</th>
                        <th class="py-2">Location</th>
                        <th class="py-2">Slots Left</th>
                        <th class="py-2 pe-3">Progress</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr
                        v-for="trek in stats.low_availability_treks"
                        :key="trek.id"
                      >
                        <td class="ps-3 fw-semibold">{{ trek.trek_name }}</td>
                        <td class="text-muted">{{ trek.location }}</td>
                        <td>
                          <span
                            class="fw-bold"
                            :class="
                              trek.available_slots === 0
                                ? 'text-danger'
                                : 'text-warning'
                            "
                          >
                            {{ trek.available_slots }}
                          </span>
                          <span class="text-muted">
                            / {{ trek.total_slots }}</span
                          >
                        </td>
                        <td class="pe-3" style="min-width: 120px">
                          <div class="progress" style="height: 8px">
                            <div
                              class="progress-bar"
                              :class="
                                trek.available_slots === 0
                                  ? 'bg-danger'
                                  : 'bg-warning'
                              "
                              :style="{
                                width:
                                  ((trek.total_slots - trek.available_slots) /
                                    trek.total_slots) *
                                    100 +
                                  '%',
                              }"
                            ></div>
                          </div>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from "vue";
import { useRouter } from "vue-router";
import api from "../../services/api";
import Navbar from "../../components/Navbar.vue";
import { useUserStore } from "../../stores/user";

const router = useRouter();
const userStore = useUserStore();
const role = computed(() => userStore.role);
const loading = ref(true);

const stats = reactive({
  total_users: 0,
  active_users: 0,
  blacklisted_users: 0,
  total_staff: 0,
  assigned_staff: 0,
  unassigned_staff: 0,
  blacklisted_staff: 0,
  total_treks: 0,
  total_bookings: 0,
  booked_count: 0,
  completed_count: 0,
  trek_status_counts: {},
  low_availability_treks: [],
  top_booked_treks: [],
});

const trekStatus = computed(() => stats.trek_status_counts || {});

const loadData = async () => {
  loading.value = true;
  try {
    const response = await api.get("/api/admin");
    Object.assign(stats, response.data);
  } catch (error) {
    const errorMsg =
      error.response?.data?.message || "Failed to load dashboard.";
    alert(errorMsg);
  } finally {
    loading.value = false;
  }
};

const downloadReport = async () => {
  try {
    const response = await api.get('/api/admin/report/download', { responseType: 'text' });
    const newWindow = window.open('', '_blank');
    newWindow.document.write(response.data);
    newWindow.document.close();
  } catch (error) {
    const errorMsg = "Report not generated yet. Please wait for the background job to run.";
    alert(errorMsg);
  }
};

onMounted(() => {
  if (role.value?.toLowerCase() !== "admin") {
    router.push("/");
  } else {
    loadData();
  }
});
</script>
