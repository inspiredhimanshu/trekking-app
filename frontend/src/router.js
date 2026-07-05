import { createRouter, createWebHistory } from "vue-router";

const routes = [
  {
    path: "/",
    component: () => import("./views/Login.vue"),
  },
  {
    path:"/register",
    component: () => import("./views/Reg.vue")
  },
  {
    path: "/user_dashboard",
    component: () => import("./views/users/Dashboard.vue")
  },
  {
    path: "/admin_dashboard",
    component: () => import("./views/admin/Dashboard.vue")
  },
  {
    path: "/admin/treks",
    component: () => import("./views/admin/Treks.vue")
  },
  {
    path: "/admin/add-trek",
    component: () => import("./views/admin/CreateTrek.vue")
  },
  {
    path: "/admin/edit-trek/:id",
    component: () => import("./views/admin/EditTrek.vue")
  },
  {
    path: "/admin/staffs",
    component: () => import("./views/admin/Staffs.vue")
  },
  {
    path: "/admin/add-manager",
    component: () => import("./views/admin/CreateManager.vue")
  },
  {
    path: "/admin/edit-manager/:id",
    component: () => import("./views/admin/EditManager.vue")
  },
  {
    path: "/admin/users",
    component: () => import("./views/admin/Users.vue")
  },
  {
    path: "/admin/bookings",
    component: () => import("./views/admin/Bookings.vue")
  },
  {
    path: "/manager_dashboard",
    component: () => import("./views/manager/Dashboard.vue")
  },
  {
    path: "/manager/trek/:id/bookings",
    component: () => import("./views/manager/TrekBookings.vue")
  },
  {
    path: "/user/trek/:id",
    component: () => import("./views/users/TrekDetail.vue")
  },
  {
    path: "/user/bookings",
    component: () => import("./views/users/MyBookings.vue")
  },
  {
    path: "/user/profile",
    component: () => import("./views/users/Profile.vue")
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
