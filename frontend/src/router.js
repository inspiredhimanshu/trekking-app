import { createRouter, createWebHistory } from "vue-router";

const routes = [
  {
    path: "/",
    component: () => import("./views/Login.vue"),
  },
  {
    path:"/register",
    component: () => import("./views/Reg.vue")
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
