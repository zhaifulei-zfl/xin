<template>
  <el-tag :type="type" size="small" :effect="effect">
    {{ label }}
  </el-tag>
</template>

<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    level: string;
    effect?: "dark" | "light";
  }>(),
  { effect: "light" }
);

const type = computed(() => {
  const map: Record<string, string> = {
    BLUE: "",
    YELLOW: "warning",
    ORANGE: "warning",
    RED: "danger",
  };
  return map[props.level] || "info";
});

const label = computed(() => {
  const map: Record<string, string> = {
    BLUE: "蓝色",
    YELLOW: "黄色",
    ORANGE: "橙色",
    RED: "红色",
  };
  return map[props.level] || props.level;
});
</script>
