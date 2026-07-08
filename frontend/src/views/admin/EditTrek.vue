<template>
    <Navbar />
    <div class="container mt-4 mb-5" v-if="roleLower === 'admin'">
      <div class="row justify-content-center">
        <div class="col-lg-8">
          <div class="d-flex align-items-center mb-4">
            <router-link
              to="/admin/treks"
              class="btn btn-outline-secondary btn-sm me-3 rounded-pill px-3"
            >
              <i class="bi bi-arrow-left"></i> Back to Treks
            </router-link>
            <h2 class="fw-bold m-3 text-dark header-title">
              Edit Trek Details
            </h2>
          </div>

          <div class="card shadow border-0 rounded-3 overflow-hidden">
            <div class="card-body p-4 p-md-5">
              <!-- Loading State -->
              <div v-if="fetching" class="text-center py-5">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading Trek Details...</span>
                </div>
              </div>

              <!-- Form State -->
              <div v-else>
                <div
                  v-if="error"
                  class="alert alert-danger shadow-sm mb-4"
                  role="alert"
                >
                  {{ error }}
                </div>
                <div
                  v-if="success"
                  class="alert alert-success shadow-sm mb-4"
                  role="alert"
                >
                  {{ success }}
                </div>

                <form @submit.prevent="handleSubmit">
                  <div class="row g-3">
                    <!-- Trek Name -->
                    <div class="col-12">
                      <label
                        for="trek_name"
                        class="form-label fw-semibold text-secondary"
                        >Trek Name</label
                      >
                      <input
                        type="text"
                        id="trek_name"
                        v-model="form.trek_name"
                        class="form-control"
                        placeholder="Enter Trek Name"
                        required
                      />
                    </div>

                    <!-- Location, Duration, Slots -->
                    <div class="col-md-4">
                      <label
                        for="location"
                        class="form-label fw-semibold text-secondary"
                        >Location</label
                      >
                      <input
                        type="text"
                        id="location"
                        v-model="form.location"
                        class="form-control"
                        placeholder="e.g. Himalayas, India"
                        required
                      />
                    </div>

                    <div class="col-md-4">
                      <label
                        for="duration"
                        class="form-label fw-semibold text-secondary"
                        >Duration (Days)</label
                      >
                      <input
                        type="number"
                        id="duration"
                        v-model.number="form.duration"
                        class="form-control"
                        min="1"
                        required
                      />
                    </div>

                    <div class="col-md-4">
                      <label
                        for="total_slots"
                        class="form-label fw-semibold text-secondary"
                        >Total Slots</label
                      >
                      <input
                        type="number"
                        id="total_slots"
                        v-model.number="form.total_slots"
                        class="form-control"
                        min="1"
                        required
                      />
                    </div>

                    <!-- Dates -->
                    <div class="col-md-6">
                      <label
                        for="start_date"
                        class="form-label fw-semibold text-secondary"
                        >Start Date</label
                      >
                      <input
                        type="date"
                        id="start_date"
                        v-model="form.start_date"
                        class="form-control"
                        required
                      />
                    </div>

                    <div class="col-md-6">
                      <label class="form-label fw-semibold text-secondary"
                        >End Date (Calculated)</label
                      >
                      <input
                        type="text"
                        :value="formatDateDisplay(calculatedEndDate)"
                        class="form-control bg-light"
                        disabled
                      />
                    </div>

                    <!-- Difficulty Level & Trek Manager aligned side-by-side -->
                    <div class="col-md-6">
                      <label
                        for="difficulty_level"
                        class="form-label fw-semibold text-secondary"
                        >Difficulty Level</label
                      >
                      <select
                        id="difficulty_level"
                        v-model="form.difficulty_level"
                        class="form-select my-4 mx-2"
                        required
                      >
                        <option value="" disabled>Select Difficulty</option>
                        <option value="Easy">Easy</option>
                        <option value="Medium">Medium</option>
                        <option value="Hard">Hard</option>
                      </select>
                    </div>

                    <div class="col-md-6">
                      <label
                        for="trek_manager_id"
                        class="form-label fw-semibold text-secondary"
                        >Trek Manager</label
                      >
                      <select
                        id="trek_manager_id"
                        v-model="form.trek_manager_id"
                        class="form-select"
                      >
                        <option :value="null">Unassigned / No Manager</option>
                        <option
                          v-for="manager in managers"
                          :key="manager.id"
                          :value="manager.id"
                        >
                          {{ manager.name }} ({{ manager.phone_number }})
                        </option>
                      </select>
                    </div>

                    <!-- Description -->
                    <div class="col-12">
                      <label
                        for="description"
                        class="form-label fw-semibold text-secondary"
                        >Description</label
                      >
                      <textarea
                        id="description"
                        v-model="form.description"
                        class="form-control"
                        rows="4"
                        placeholder="Provide detailed description of the trek..."
                        required
                      ></textarea>
                      <div class="form-text mt-2 text-muted-custom">
                        <i class="bi bi-info-circle me-1"></i>
                        Status:
                        <span class="fw-bold">{{
                          form.trek_manager_id ? "Open" : "Upcoming"
                        }}</span>
                        (automatically updated based on manager assignment).
                      </div>
                    </div>

                    <!-- Actions -->
                    <div class="col-12 mt-4 d-flex justify-content-end gap-3">
                      <router-link
                        to="/admin/treks"
                        class="btn btn-light px-4 py-2 rounded-pill mx-1 my-1"
                      >
                        Cancel
                      </router-link>
                      <button
                        type="submit"
                        class="btn btn-primary px-4 py-2 rounded-pill shadow-sm mx-1 my-1"
                        :disabled="submitting"
                      >
                        <span
                          v-if="submitting"
                          class="spinner-border spinner-border-sm me-2"
                          role="status"
                          aria-hidden="true"
                        ></span>
                        Save Changes
                      </button>
                    </div>
                  </div>
                </form>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import api from "../../services/api";
import Navbar from "../../components/Navbar.vue";
import { useUserStore } from "../../stores/user";

const router = useRouter();
const route = useRoute();
const userStore = useUserStore();
const role = computed(() => userStore.role);
const roleLower = computed(() => (role.value || "").toLowerCase());

const trekId = route.params.id;

const managers = ref([]);
const fetching = ref(true);
const error = ref(null);
const success = ref(null);
const submitting = ref(false);

const form = reactive({
  trek_name: "",
  location: "",
  description: "",
  duration: 1,
  difficulty_level: "",
  total_slots: 10,
  start_date: "",
  trek_manager_id: null,
});

const calculatedEndDate = computed(() => {
  if (!form.start_date || !form.duration) return "";
  const date = new Date(form.start_date);
  date.setDate(date.getDate() + parseInt(form.duration));
  const yyyy = date.getFullYear();
  const mm = String(date.getMonth() + 1).padStart(2, "0");
  const dd = String(date.getDate()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}`;
});

const formatDateDisplay = (dateStr) => {
  if (!dateStr) return "Enter Start Date & Duration";
  const date = new Date(dateStr);
  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
};

const fetchTrekDetails = async () => {
  fetching.value = true;
  error.value = null;
  try {
    const response = await api.get(`/api/admin/trek/${trekId}`);
    const trek = response.data.trek;
    if (trek) {
      form.trek_name = trek.trek_name || "";
      form.location = trek.location || "";
      form.description = trek.description || "";
      form.duration = trek.duration || 1;
      form.difficulty_level = trek.difficulty_level || "";
      form.total_slots = trek.total_slots || 10;
      form.start_date = trek.start_date || "";
      form.trek_manager_id = trek.trek_manager_id || null;
    } else {
      error.value = "Trek data not found.";
    }
  } catch (err) {
    const errorMsg =
      err.response?.data?.message ||
      err.response?.data?.error ||
      "Failed to load trek details.";
    error.value = errorMsg;
  } finally {
    fetching.value = false;
  }
};

const fetchManagers = async (includeId = null) => {
  try {
    let url = "/api/admin/trek_managers?status=unassigned";
    if (includeId) {
      url += `&include_manager_id=${includeId}`;
    }
    const response = await api.get(url);
    managers.value = response.data.managers || [];
  } catch (err) {
    console.error("Failed to load managers", err);
  }
};

const handleSubmit = async () => {
  submitting.value = true;
  error.value = null;
  success.value = null;

  try {
    const payload = {
      trek_name: form.trek_name,
      location: form.location,
      description: form.description,
      duration: form.duration,
      difficulty_level: form.difficulty_level,
      total_slots: form.total_slots,
      available_slots: form.total_slots,
      start_date: form.start_date,
      end_date: calculatedEndDate.value,
      trek_manager_id: form.trek_manager_id,
    };

    const response = await api.put(`/api/admin/edit_trek/${trekId}`, payload);
    success.value = response.data.message || "Trek updated successfully!";
    setTimeout(() => {
      router.push("/admin/treks");
    }, 1500);
  } catch (err) {
    const errorMsg =
      err.response?.data?.message ||
      err.response?.data?.error ||
      "An error occurred while updating the trek.";
    error.value = errorMsg;
  } finally {
    submitting.value = false;
  }
};

onMounted(async () => {
  if (role.value?.toLowerCase() !== "admin") {
    router.push("/");
  } else {
    await fetchTrekDetails();
    await fetchManagers(form.trek_manager_id);
  }
});
</script>

<style scoped>
.header-title {
  font-family: "Outfit", "Inter", sans-serif;
  letter-spacing: -0.5px;
}

.text-muted-custom {
  font-size: 0.85rem;
  color: #6c757d;
}

.form-select,
.form-control {
  border: 1px solid #ced4da;
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 0.95rem;
  color: #212529;
  box-shadow: none;
  transition:
    border-color 0.15s ease-in-out,
    box-shadow 0.15s ease-in-out;
}

.form-select:focus,
.form-control:focus {
  border-color: #86b7fe;
  box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.15);
}
</style>
