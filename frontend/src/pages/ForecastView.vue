<template>
  <div class="forecast-view">
    <div class="page-header">
      <h2>洪水预报</h2>
    </div>

    <el-row :gutter="20">
      <!-- 左侧：配置面板 -->
      <el-col :span="8">
        <el-card>
          <template #header><span>预报配置</span></template>
          <el-form label-width="100px">
            <el-form-item label="预报站点">
              <el-select v-model="stationId" filterable placeholder="选择站点">
                <el-option
                  v-for="s in stations"
                  :key="s.id"
                  :label="`${s.code} - ${s.name}`"
                  :value="s.id"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="预报模型">
              <el-select v-model="modelName" placeholder="选择模型">
                <el-option
                  v-for="m in models"
                  :key="m.name"
                  :label="m.display_name"
                  :value="m.name"
                >
                  <span>{{ m.display_name }}</span>
                  <span style="color: #909399; font-size: 12px; margin-left: 8px">
                    {{ m.description }}
                  </span>
                </el-option>
              </el-select>
            </el-form-item>
            <el-form-item label="预见期">
              <el-input-number v-model="leadTime" :min="1" :max="168" />
              <span style="margin-left: 8px; color: #909399">小时</span>
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                :loading="running"
                :disabled="!stationId"
                @click="runForecast"
              >
                <el-icon><VideoPlay /></el-icon>
                运行预报
              </el-button>
            </el-form-item>
          </el-form>

          <!-- 精度指标 -->
          <div v-if="metrics" style="margin-top: 20px">
            <el-divider />
            <h4>精度评定</h4>
            <div class="metrics">
              <div class="metric-item">
                <span class="metric-label">NSE</span>
                <span class="metric-value">{{ metrics.NSE ?? "-" }}</span>
              </div>
              <div class="metric-item">
                <span class="metric-label">RMSE</span>
                <span class="metric-value">{{ metrics.RMSE ?? "-" }}</span>
              </div>
              <div class="metric-item">
                <span class="metric-label">MAE</span>
                <span class="metric-value">{{ metrics.MAE ?? "-" }}</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：预报结果图表 -->
      <el-col :span="16">
        <el-card>
          <template #header>
            <span>预报结果</span>
            <span v-if="forecastResults.length" style="color: #909399; margin-left: 12px">
              共 {{ forecastResults.length }} 条
            </span>
          </template>
          <div v-if="forecastResults.length" class="chart-container">
            <HydroGraph ref="hydroGraphRef" />
          </div>
          <el-empty v-else description="请配置参数后运行预报" />

          <!-- 预报结果表格 -->
          <el-table
            v-if="forecastResults.length"
            :data="forecastResults"
            stripe
            size="small"
            max-height="300"
            style="margin-top: 16px"
          >
            <el-table-column label="预见期" width="80">
              <template #default="{ row }">{{ row.lead_time }}h</template>
            </el-table-column>
            <el-table-column prop="target_time" label="预报时间" width="180">
              <template #default="{ row }">{{ formatTime(row.target_time) }}</template>
            </el-table-column>
            <el-table-column prop="predicted_value" label="预报值" width="100" />
            <el-table-column label="置信区间" min-width="160">
              <template #default="{ row }">
                [{{ row.confidence_lower }}, {{ row.confidence_upper }}]
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { ElMessage } from "element-plus";
import dayjs from "dayjs";
import { listStations, type Station } from "@/api/stations";
import {
  listModels,
  runForecast as runForecastApi,
  type ForecastResult,
  type ModelInfo,
} from "@/api/forecasts";
import HydroGraph from "@/components/HydroGraph.vue";

const stations = ref<Station[]>([]);
const models = ref<ModelInfo[]>([]);
const stationId = ref<number | null>(null);
const modelName = ref("xinanjiang");
const leadTime = ref(24);
const running = ref(false);
const forecastResults = ref<ForecastResult[]>([]);
const metrics = ref<Record<string, number | null> | null>(null);
const hydroGraphRef = ref<InstanceType<typeof HydroGraph> | null>(null);

const formatTime = (t: string) => dayjs(t).format("YYYY-MM-DD HH:mm");

async function loadStations() {
  const res = await listStations({ limit: 100 });
  stations.value = res.data;
}

async function loadModels() {
  const res = await listModels();
  models.value = res.data;
}

async function runForecast() {
  if (!stationId.value) return;
  running.value = true;
  try {
    const res = await runForecastApi({
      station_id: stationId.value,
      model_name: modelName.value,
      lead_time: leadTime.value,
    });
    forecastResults.value = res.data;

    // 更新图表
    if (hydroGraphRef.value) {
      hydroGraphRef.value.setData({
        forecasts: res.data.map((r: ForecastResult) => ({
          time: dayjs(r.target_time).format("MM-DD HH:mm"),
          value: r.predicted_value,
          lower: r.confidence_lower,
          upper: r.confidence_upper,
        })),
        observations: [], // 需要另外加载
      });
    }

    ElMessage.success(`预报完成，共 ${res.data.length} 条结果`);
  } catch {
    forecastResults.value = [];
  } finally {
    running.value = false;
  }
}

onMounted(() => {
  loadStations();
  loadModels();
});
</script>

<style scoped>
.metrics {
  display: flex;
  gap: 16px;
}
.metric-item {
  text-align: center;
}
.metric-label {
  display: block;
  font-size: 12px;
  color: #909399;
}
.metric-value {
  display: block;
  font-size: 20px;
  font-weight: 600;
  color: var(--color-primary);
}
</style>
