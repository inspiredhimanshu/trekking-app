<template>
    <Navbar />
    <div
      class="container mt-4 mb-5"
      v-if="role && role.toLowerCase() === 'admin'"
    >
      <div class="row justify-content-center">
        <div class="col-lg-6">
          <div class="d-flex align-items-center mb-4">
            <router-link
              to="/admin/staffs"
              class="btn btn-outline-secondary btn-sm me-3 rounded-pill px-3"
            >
              <i class="bi bi-arrow-left mx-3"></i> Back to Staff
            </router-link>
            <h2 class="fw-bold m-0 text-dark header-title">Add Trek Manager</h2>
          </div>

          <div class="card shadow border-0 rounded-3 overflow-hidden">
            <div class="card-body p-4 p-md-5">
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
                  <!-- Name -->
                  <div class="col-12">
                    <label
                      for="name"
                      class="form-label fw-semibold text-secondary"
                      >Full Name</label
                    >
                    <input
                      type="text"
                      id="name"
                      v-model="name"
                      class="form-control"
                      placeholder="Enter full name"
                      required
                    />
                  </div>

                  <!-- Email -->
                  <div class="col-12">
                    <label
                      for="email"
                      class="form-label fw-semibold text-secondary"
                      >Email Address</label
                    >
                    <input
                      type="email"
                      id="email"
                      v-model="email"
                      class="form-control"
                      placeholder="Enter email address"
                      required
                    />
                  </div>

                  <!-- Password -->
                  <div class="col-12">
                    <label
                      for="password"
                      class="form-label fw-semibold text-secondary"
                      >Password</label
                    >
                    <input
                      type="password"
                      id="password"
                      v-model="password"
                      class="form-control"
                      placeholder="Enter password"
                      required
                    />
                  </div>

                  <!-- Phone Number -->
                  <div class="col-12">
                    <label
                      for="phone_number"
                      class="form-label fw-semibold text-secondary"
                      >Phone Number</label
                    >
                    <input
                      type="text"
                      id="phone_number"
                      v-model="phone_number"
                      class="form-control"
                      placeholder="Enter phone number"
                      required
                    />
                  </div>

                  <!-- Actions -->
                  <div class="col-12 mt-4 d-flex justify-content-end gap-3">
                    <router-link
                      to="/admin/staffs"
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
                      Create Manager
                    </button>
                  </div>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import api from "../../services/api";
import Navbar from "../../components/Navbar.vue";
import { useUserStore } from "../../stores/user";

const router = useRouter();
const userStore = useUserStore();
const role = computed(() => userStore.role);

const name = ref("");
const email = ref("");
const password = ref("");
const phone_number = ref("");

const error = ref(null);
const success = ref(null);
const submitting = ref(false);

const handleSubmit = () => {
  submitting.value = true;
  error.value = null;
  success.value = null;

  api
    .post("/api/admin/add_trek_manager", {
      name: name.value,
      email: email.value,
      password: password.value,
      phone_number: phone_number.value,
    })
    .then((response) => {
      success.value =
        response.data.message || "Trek manager created successfully!";
      setTimeout(() => {
        router.push("/admin/staffs");
      }, 1500);
    })
    .catch((err) => {
      const errorMsg =
        err.response?.data?.message ||
        err.response?.data?.error ||
        "Failed to create manager.";
      error.value = errorMsg;
      submitting.value = false;
    });
};

onMounted(() => {
  if (role.value?.toLowerCase() !== "admin") {
    router.push("/");
  }
});
</script>

<style scoped>
.header-title {
  font-family: "Outfit", "Inter", sans-serif;
  letter-spacing: -0.5px;
}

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

.form-control:focus {
  border-color: #86b7fe;
  box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.15);
}
</style>
