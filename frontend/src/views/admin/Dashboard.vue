<template>
    <!-- Dashboard showing total treks, users, staff, and bookings -->
    <Navbar />
    <div class="container mt-4" v-if="role?.toLowerCase() === 'admin'">
        <div class="mb-4 fs-4 fw-bold"> Admin Dashboard</div>
        <div class="row">
            <div class="col-md-4 my-2">
                <div class="card text-center shadow p-3">
                    <h5>Total Users</h5>
                    <h2 class="text-primary">{{ totalUsers }}</h2>
                    <div>
                        <router-link to="/admin/users" class="btn btn-outline-info btn-sm mt-2">
                            Manage Users
                        </router-link>
                    </div>
                </div>
            </div>
            <div class="col-md-4 my-2">
                <div class="card text-center shadow p-3">
                    <h5>Total Staff</h5>
                    <h2 class="text-primary">{{ totalStaff }}</h2>
                    <div>
                        <router-link to="/admin/staffs" class="btn btn-outline-info btn-sm mt-2">
                            Manage Staff
                        </router-link>
                    </div>
                </div>
            </div>
            <div class="col-md-4 my-2">
                <div class="card text-center shadow p-3">
                    <h5>Total Treks</h5>
                    <h2 class="text-primary">{{ totalTreks }}</h2>
                    <div>
                        <router-link to="/admin/treks" class="btn btn-outline-info btn-sm mt-2">
                            Manage Treks
                        </router-link>
                    </div>
                </div>
            </div>
            <div class="col-md-4 my-2">
                <div class="card text-center shadow p-3">
                    <h5>Total Bookings</h5>
                    <h2 class="text-primary">{{ totalBookings }}</h2>
                    <div>
                        <router-link to="/admin/bookings" class="btn btn-outline-info btn-sm mt-2">
                            Manage Bookings
                        </router-link>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import api from "../../services/api";
import Navbar from "../../components/Navbar.vue";
import { useUserStore } from "../../stores/user";

const router = useRouter();
const userStore = useUserStore();

const totalTreks = ref(0);
const totalUsers = ref(0);
const totalStaff = ref(0);
const totalBookings = ref(0);
const role = computed(() => userStore.role);

const loadData = async () => {
    try {
        const response = await api.get("/api/admin");
        totalTreks.value = response.data.total_treks;
        totalStaff.value = response.data.total_staff;
        totalUsers.value = response.data.total_users;
        totalBookings.value = response.data.total_bookings;
    } catch (error) {
        const errorMsg = error.response?.data?.message || error.response?.data?.error || "An error Occured";
        alert(errorMsg);
        userStore.clearUser();
        router.push("/");
    }
}

onMounted(() => {
    loadData()
})


</script>
