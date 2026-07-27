<template>
  <div class="history-compare">
    <div class="page-header">
      <h2>历史对比分析</h2>
    </div>

    <el-card>
      <el-form :inline="true">
        <el-form-item label="站点">
          <el-select v-model="stationId" filterable placeholder="选择站点" @change="loadCompare">
            <el-option
              v-for="s in stations"
              :key="s.id"
              :label="`${s.code} - ${s.name}`"
              :value="s.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="dateRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始"
            end-placeholder="结束"
            @change="loadCompare"
          />
        </el-form-item>
        <el-form-item label="数据类型">
          <el-select v-model="predictedType" @change="loadCompare">
            <el-option label="水位" value="WATER_LEVEL" />
            <el-option label="流量" value="DISCHARGE" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row :gutter="20" style="margin-top: 20px">
      <!-- 时间序列对比 -->
      <el-col :span="16">
        <el-card>
          <template #header><span>预报 vs 实测过程线</span></template>
          <div v-if="hasData" class="chart-container">
            <LineChart ref="chartRef" />
          </div>
          <el-empty v-else description="请选择站点和时间范围后查看" />
        </el-card>
      </el-col>

      <!-- 散点图 + 统计 -->
      <el-col :span="8">
        <el-card>
          <template #header><span>散点图与统计</span></template>
          <div v-if="hasData" class="chart-container" style="height: 300px">
            <LineChart ref="scatterRef" />
          </div>
          <div v-if="statsResult.nse !== null" class="stats-panel">
            <div class="stat-row">
              <span class="stat-label">NSE (效率系数)</span>
              <span :class="['stat-val', statsResult.nse > 0.5 ? 'good' : 'bad']">
                {{ statsResult.nse }}
              </span>
            </div>
            <div class="stat-row">
              <span class="stat-label">RMSE (均方根误差)</span>
              <span class="stat-val">{{ statsResult.rmse }}</span>
            </div>
            <div class="stat-row">
              <span class="stat-label">MAE (平均绝对误差)</span>
              <span class="stat-val">{{ statsResult.mae }}</span>
            </div>
          </div>
          <el-empty v-else description="暂无统计数据" :image-size="60" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import dayjs from "dayjs";
import { listStations, type Station } from "@/api/stations";
import { getForecastCompare } from "@/api/forecasts";
import LineChart from "@/components/LineChart.vue";

const stations = ref<Station[]>([]);
const stationId = ref<number | null>(null);
const predictedType = ref("WATER_LEVEL");
const dateRange = ref<[Date, Date]>([
  dayjs().subtract(7, "day").toDate(),
  new Date(),
]);
const chartRef = ref<InstanceType<typeof LineChart> | null>(null);
const scatterRef = ref<InstanceType<typeof LineChart> | null>(null);
const hasData = ref(false);

const statsResult = ref({ nse: null as number | null, rmse: null as number | null, mae: null as number | null });

async function loadStations() {
  const res = await listStations({ limit: 100 });
  stations.value = res.data;
}

async function loadCompare() {
  if (!stationId.value || !dateRange.value) return;

  const params = {
    station_id: stationId.value,
    start_time: dayjs(dateRange.value[0]).format("YYYY-MM-DDTHH:mm:ss"),
    end_time: dayjs(dateRange.value[1]).format("YYYY-MM-DDTHH:mm:ss"),
    predicted_type: predictedType.value,
  };

  try {
    const res = await getForecastCompare(params);
    const { forecasts, observations } = res.data;

    if (!forecasts.length && !observations.length) {
      hasData.value = false;
      return;
    }
    hasData.value = true;

    // 过程线: 实测 + 预报 (取最近一次预报)
    if (chartRef.value) {
      const obsSeries = observations.map((o: any) => ({
        time: dayjs(o.time).format("MM-DD HH:mm"),
        value: o.value,
      }));
      const fcstSeries = forecasts.map((f: any) => ({
        time: dayjs(f.time).format("MM-DD HH:mm"),
        value: f.value,
      }));
      chartRef.value.setMultipleSeries([
        { data: obsSeries, name: "实测", color: "#409eff" },
        { data: fcstSeries, name: "预报", color: "#e6a23c" },
      ]);
    }

    // 散点图: 找到时间匹配的预报和实测
    const obsMap = new Map(observations.map((o: any) => [dayjs(o.time).format("YYYY-MM-DDTHH"), o.value]));
    const matched = forecasts
      .map((f: any) => {
        const key = dayjs(f.time).format("YYYY-MM-DDTHH");
        const obs = obsMap.get(key);
        return obs !== undefined ? { obs, pred: f.value } : null;
      })
      .filter(Boolean);

    if (scatterRef.value && matched.length > 0) {
      scatterRef.value.setScatterData(
        matched.map((m: any) => [m.obs, m.pred]),
        "实测",
        "预报"
      );
    }

    // 计算统计
    if (matched.length >= 3) {
      const obsArr = matched.map((m: any) => m.obs);
      const predArr = matched.map((m: any) => m.pred);
      const meanObs = obsArr.reduce((a: number, b: number) => a + b, 0) / obsArr.length;
      const ssRes = obsArr.reduce((s: number, o: number, i: number) => s + (o - predArr[i]) ** 2, 0);
      const ssTot = obsArr.reduce((s: number, o: number) => s + (o - meanObs) ** 2, 0);
      statsResult.value.nse = Math.round((1 - ssRes / (ssTot || 1)) * 10000) / 10000;
      statsResult.value.rmse = Math.round(Math.sqrt(ssRes / matched.length) * 100) / 100;
      statsResult.value.mae =
        Math.round((obsArr.reduce((s: number, o: number, i: number) => s + Math.abs(o - predArr[i]), 0) / matched.length) * 100) / 100;
    }
  } catch {
    hasData.value = false;
  }
}

onMounted(() => loadStations());
</script>

<style scoped>
.stats-panel {
  margin-top: 16px;
}
.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}
.stat-label {
  color: #909399;
  font-size: 13px;
}
.stat-val {
  font-weight: 600;
}
.stat-val.good {
  color: var(--color-success);
}
.stat-val.bad {
  color: var(--color-danger);
}
</style>
