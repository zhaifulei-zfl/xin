<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>概览大屏</h2>
    </div>

    <!-- KPI 卡片 -->
    <div class="card-row">
      <div class="stat-card">
        <div class="label">站点总数</div>
        <div class="value">{{ stats.stationCount }}</div>
      </div>
      <div class="stat-card">
        <div class="label">今日预警</div>
        <div class="value" style="color: var(--color-danger)">{{ stats.alertCount }}</div>
      </div>
      <div class="stat-card">
        <div class="label">预报任务</div>
        <div class="value">{{ stats.forecastCount }}</div>
      </div>
      <div class="stat-card">
        <div class="label">数据总量</div>
        <div class="value">{{ stats.dataCount }}</div>
      </div>
    </div>

    <!-- 最近预警 -->
    <el-card class="section-card" style="margin-bottom: 20px">
      <template #header>
        <span>最近预警</span>
        <el-button style="float: right" text type="primary" @click="$router.push('/alerts')">
          查看全部
        </el-button>
      </template>
      <el-table :data="recentAlerts" stripe size="small">
        <el-table-column prop="alert_level" label="级别" width="80">
          <template #default="{ row }">
            <el-tag :type="alertLevelType(row.alert_level)" size="small">
              {{ alertLevelLabel(row.alert_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="message" label="预警信息" />
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column prop="is_resolved" label="状态" width="80">
          <template #default="{ row }">
            {{ row.is_resolved ? "已解除" : "进行中" }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 最近水位过程线 -->
    <el-card class="section-card">
      <template #header>
        <span>最近水位过程线</span>
        <el-select
          v-model="selectedStation"
          placeholder="选择站点"
          style="float: right; width: 200px"
          size="small"
          @change="loadChartData"
        >
          <el-option
            v-for="s in stations"
            :key="s.id"
            :label="s.name"
            :value="s.id"
          />
        </el-select>
      </template>
      <div class="chart-container">
        <LineChart ref="chartRef" />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { listStations, type Station } from "@/api/stations";
import { listAlerts, type Alert } from "@/api/alerts";
import { listWaterLevels, type ObservationRecord } from "@/api/observations";
import { listForecasts } from "@/api/forecasts";
import LineChart from "@/components/LineChart.vue";
import dayjs from "dayjs";

const stats = ref({ stationCount: 0, alertCount: 0, forecastCount: 0, dataCount: 0 });
const recentAlerts = ref<Alert[]>([]);
const stations = ref<Station[]>([]);
const selectedStation = ref<number | null>(null);
const chartRef = ref<InstanceType<typeof LineChart> | null>(null);

const alertLevelType = (level: string) => {
  const map: Record<string, string> = { BLUE: "", YELLOW: "warning", ORANGE: "warning", RED: "danger" };
  return map[level] || "info";
};

const alertLevelLabel = (level: string) => {
  const map: Record<string, string> = { BLUE: "蓝色", YELLOW: "黄色", ORANGE: "橙色", RED: "红色" };
  return map[level] || level;
};

const formatTime = (t: string) => dayjs(t).format("YYYY-MM-DD HH:mm");

async function loadStats() {
  try {
    const [sRes, aRes, fRes] = await Promise.all([
      listStations(),
      listAlerts({ is_resolved: false }),
      listForecasts({ station_id: 0 }),
    ]);
    stats.value.stationCount = sRes.data.length;
    stats.value.alertCount = aRes.data.length;
    stats.value.forecastCount = 0; // 暂不总计
  } catch {}
}

async function loadAlerts() {
  try {
    const res = await listAlerts({ limit: 5 });
    recentAlerts.value = res.data;
  } catch {}
}

async function loadStations() {
  try {
    const res = await listStations({ limit: 100 });
    stations.value = res.data;
    if (res.data.length > 0) {
      selectedStation.value = res.data[0].id;
      await loadChartData();
    }
  } catch {}
}

async function loadChartData() {
  if (!selectedStation.value || !chartRef.value) return;
  const end = dayjs().format("YYYY-MM-DDTHH:mm:ss");
  const start = dayjs().subtract(7, "day").format("YYYY-MM-DDTHH:mm:ss");
  try {
    const res = await listWaterLevels({
      station_id: selectedStation.value,
      start_time: start,
      end_time: end,
    });
    const data = res.data.map((r: ObservationRecord) => ({
      time: dayjs(r.time).format("MM-DD HH:mm"),
      value: r.value,
    }));
    chartRef.value.setData(data, "水位 (m)");
  } catch {}
}

onMounted(() => {
  loadStats();
  loadAlerts();
  loadStations();
});
</script>

<style scoped>
.section-card {
  background: #fff;
}
</style>
