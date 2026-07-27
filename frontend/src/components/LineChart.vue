<template>
  <div ref="chartDom" :style="{ width: '100%', height: height }" />
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from "vue";
import * as echarts from "echarts";

const props = withDefaults(
  defineProps<{
    height?: string;
    title?: string;
  }>(),
  { height: "400px", title: "" }
);

const chartDom = ref<HTMLDivElement>();
let chart: echarts.ECharts | null = null;

function initChart() {
  if (!chartDom.value) return;
  chart = echarts.init(chartDom.value);
}

function buildOption(
  data: { time: string; value: number }[],
  yAxisName: string
): echarts.EChartsOption {
  return {
    title: props.title ? { text: props.title, left: "center" } : undefined,
    tooltip: { trigger: "axis" },
    xAxis: {
      type: "category",
      data: data.map((d) => d.time),
    },
    yAxis: {
      type: "value",
      name: yAxisName,
    },
    series: [
      {
        type: "line",
        data: data.map((d) => d.value),
        smooth: true,
        areaStyle: { opacity: 0.15 },
      },
    ],
  };
}

function setData(data: { time: string; value: number }[], yAxisName: string) {
  if (!chart) initChart();
  chart?.setOption(buildOption(data, yAxisName));
}

function setMultipleSeries(
  series: { data: { time: string; value: number }[]; name: string; color: string }[]
) {
  if (!chart) initChart();
  // Merge all times as x-axis
  const allTimes = [...new Set(series.flatMap((s) => s.data.map((d) => d.time)))].sort();
  chart?.setOption({
    tooltip: { trigger: "axis" },
    legend: { data: series.map((s) => s.name) },
    xAxis: { type: "category", data: allTimes },
    yAxis: { type: "value" },
    series: series.map((s) => ({
      name: s.name,
      type: "line",
      data: allTimes.map((t) => {
        const found = s.data.find((d) => d.time === t);
        return found ? found.value : null;
      }),
      smooth: true,
      lineStyle: { color: s.color },
      itemStyle: { color: s.color },
    })),
  });
}

function setScatterData(
  data: [number, number][],
  xName: string,
  yName: string
) {
  if (!chart) initChart();
  chart?.setOption({
    tooltip: { trigger: "item", formatter: (p: any) => `${xName}: ${p.value[0]}<br/>${yName}: ${p.value[1]}` },
    xAxis: { type: "value", name: xName },
    yAxis: { type: "value", name: yName },
    series: [
      {
        type: "scatter",
        data,
        symbolSize: 8,
      },
    ],
  });
}

function resize() {
  chart?.resize();
}

onMounted(() => initChart());
</script>
