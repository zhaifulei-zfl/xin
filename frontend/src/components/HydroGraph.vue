<template>
  <div ref="chartDom" style="width: 100%; height: 400px" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import * as echarts from "echarts";

const chartDom = ref<HTMLDivElement>();
let chart: echarts.ECharts | null = null;

interface ForecastPoint {
  time: string;
  value: number;
  lower: number | null;
  upper: number | null;
}

interface ObsPoint {
  time: string;
  value: number;
}

function initChart() {
  if (!chartDom.value) return;
  chart = echarts.init(chartDom.value);
}

function setData(data: {
  forecasts: ForecastPoint[];
  observations: ObsPoint[];
}) {
  if (!chart) initChart();

  const forecastTimes = data.forecasts.map((f) => f.time);
  const obsTimes = data.observations.map((o) => o.time);
  const allTimes = [...new Set([...obsTimes, ...forecastTimes])].sort();

  const series: any[] = [];

  // 实测数据
  if (data.observations.length > 0) {
    series.push({
      name: "实测",
      type: "line",
      data: allTimes.map((t) => {
        const found = data.observations.find((o) => o.time === t);
        return found ? found.value : null;
      }),
      smooth: true,
      lineStyle: { color: "#409eff", width: 2 },
      itemStyle: { color: "#409eff" },
    });
  }

  // 预报数据
  if (data.forecasts.length > 0) {
    series.push({
      name: "预报",
      type: "line",
      data: allTimes.map((t) => {
        const found = data.forecasts.find((f) => f.time === t);
        return found ? found.value : null;
      }),
      smooth: true,
      lineStyle: { color: "#e6a23c", type: "dashed", width: 2 },
      itemStyle: { color: "#e6a23c" },
    });

    // 置信区间
    const hasConfidence = data.forecasts.some((f) => f.lower !== null);
    if (hasConfidence) {
      series.push({
        name: "置信区间",
        type: "line",
        data: allTimes.map((t) => {
          const found = data.forecasts.find((f) => f.time === t);
          return found?.upper ?? null;
        }),
        lineStyle: { opacity: 0 },
        areaStyle: { opacity: 0 },
        stack: "confidence",
        silent: true,
      });
      series.push({
        name: "置信区间",
        type: "line",
        data: allTimes.map((t) => {
          const found = data.forecasts.find((f) => f.time === t);
          return found ? (found.upper ?? 0) - (found.lower ?? 0) : null;
        }),
        lineStyle: { opacity: 0 },
        areaStyle: { color: "#e6a23c", opacity: 0.15 },
        stack: "confidence",
        silent: true,
      });
    }
  }

  chart?.setOption({
    tooltip: { trigger: "axis" },
    legend: { data: ["实测", "预报"] },
    xAxis: { type: "category", data: allTimes },
    yAxis: { type: "value", name: "水位 (m)" },
    series,
  });
}

onMounted(() => initChart());
</script>
