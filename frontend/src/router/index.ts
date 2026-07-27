import { createRouter, createWebHistory } from "vue-router";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "Dashboard",
      component: () => import("@/pages/Dashboard.vue"),
    },
    {
      path: "/stations",
      name: "Stations",
      component: () => import("@/pages/StationList.vue"),
    },
    {
      path: "/import",
      name: "DataImport",
      component: () => import("@/pages/DataImport.vue"),
    },
    {
      path: "/forecast",
      name: "Forecast",
      component: () => import("@/pages/ForecastView.vue"),
    },
    {
      path: "/alerts",
      name: "Alerts",
      component: () => import("@/pages/AlertManage.vue"),
    },
    {
      path: "/history",
      name: "History",
      component: () => import("@/pages/HistoryCompare.vue"),
    },
  ],
});

export default router;
