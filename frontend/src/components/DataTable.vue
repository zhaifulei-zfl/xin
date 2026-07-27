<template>
  <el-table
    :data="data"
    stripe
    border
    :height="height"
    v-loading="loading"
    v-bind="$attrs"
  >
    <el-table-column
      v-for="col in columns"
      :key="col.prop"
      v-bind="col"
    />
  </el-table>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    data: any[];
    columns: any[];
    height?: string;
    loading?: boolean;
  }>(),
  { height: undefined, loading: false }
);
</script>
