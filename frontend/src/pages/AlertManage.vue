<template>
  <div class="alert-manage">
    <div class="page-header">
      <h2>预警管理</h2>
    </div>

    <el-tabs v-model="activeTab">
      <!-- 预警规则 -->
      <el-tab-pane label="预警规则" name="rules">
        <div class="table-toolbar">
          <div />
          <el-button type="primary" @click="showRuleDialog = true">
            <el-icon><Plus /></el-icon>
            新建规则
          </el-button>
        </div>
        <el-table :data="rules" stripe>
          <el-table-column label="站点" min-width="140">
            <template #default="{ row }">
              {{ getStationName(row.station_id) }}
            </template>
          </el-table-column>
          <el-table-column prop="alert_type" label="类型" width="100">
            <template #default="{ row }">
              {{ typeLabel(row.alert_type) }}
            </template>
          </el-table-column>
          <el-table-column prop="alert_level" label="级别" width="80">
            <template #default="{ row }">
              <el-tag :type="levelType(row.alert_level)" size="small">
                {{ levelLabel(row.alert_level) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="阈值" width="120">
            <template #default="{ row }">
              {{ row.comparison }} {{ row.threshold_value }}
            </template>
          </el-table-column>
          <el-table-column prop="message_template" label="消息模板" min-width="240" />
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button link type="danger" size="small" @click="handleDeleteRule(row)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- 预警记录 -->
      <el-tab-pane label="预警记录" name="alerts">
        <div class="table-toolbar">
          <div>
            <el-select
              v-model="alertFilter.resolved"
              placeholder="处理状态"
              clearable
              style="width: 140px"
              @change="loadAlerts"
            >
              <el-option label="进行中" :value="false" />
              <el-option label="已解除" :value="true" />
            </el-select>
            <el-select
              v-model="alertFilter.level"
              placeholder="预警级别"
              clearable
              style="width: 140px; margin-left: 12px"
              @change="loadAlerts"
            >
              <el-option label="红色" value="RED" />
              <el-option label="橙色" value="ORANGE" />
              <el-option label="黄色" value="YELLOW" />
              <el-option label="蓝色" value="BLUE" />
            </el-select>
          </div>
        </div>
        <el-table :data="alerts" stripe>
          <el-table-column prop="alert_level" label="级别" width="80">
            <template #default="{ row }">
              <el-tag :type="levelType(row.alert_level)" size="small">
                {{ levelLabel(row.alert_level) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="message" label="预警信息" min-width="280" />
          <el-table-column prop="actual_value" label="实际值" width="100" />
          <el-table-column prop="threshold_value" label="阈值" width="100" />
          <el-table-column prop="created_at" label="触发时间" width="170">
            <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
          </el-table-column>
          <el-table-column prop="is_resolved" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.is_resolved ? 'success' : 'danger'" size="small">
                {{ row.is_resolved ? "已解除" : "进行中" }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button
                v-if="!row.is_resolved"
                link
                type="primary"
                size="small"
                @click="handleResolve(row)"
              >
                解除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- 新建规则对话框 -->
    <el-dialog v-model="showRuleDialog" title="新建预警规则" width="500px">
      <el-form :model="ruleForm" label-width="120px">
        <el-form-item label="站点">
          <el-select v-model="ruleForm.station_id" filterable placeholder="选择站点">
            <el-option
              v-for="s in stations"
              :key="s.id"
              :label="`${s.code} - ${s.name}`"
              :value="s.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="预警类型">
          <el-select v-model="ruleForm.alert_type">
            <el-option label="水位" value="WATER_LEVEL" />
            <el-option label="流量" value="DISCHARGE" />
            <el-option label="降雨" value="RAINFALL" />
          </el-select>
        </el-form-item>
        <el-form-item label="预警级别">
          <el-select v-model="ruleForm.alert_level">
            <el-option label="蓝色" value="BLUE" />
            <el-option label="黄色" value="YELLOW" />
            <el-option label="橙色" value="ORANGE" />
            <el-option label="红色" value="RED" />
          </el-select>
        </el-form-item>
        <el-form-item label="阈值">
          <el-input-number v-model="ruleForm.threshold_value" />
        </el-form-item>
        <el-form-item label="比较方式">
          <el-select v-model="ruleForm.comparison">
            <el-option label="大于 (>)" value=">" />
            <el-option label="小于 (<)" value="<" />
            <el-option label="大于等于 (>=)" value=">=" />
            <el-option label="小于等于 (<=)" value="<=" />
          </el-select>
        </el-form-item>
        <el-form-item label="消息模板">
          <el-input v-model="ruleForm.message_template" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRuleDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateRule">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import dayjs from "dayjs";
import { listStations, type Station } from "@/api/stations";
import {
  listAlertRules,
  createAlertRule,
  deleteAlertRule,
  listAlerts,
  resolveAlert,
  type AlertRule,
  type Alert,
} from "@/api/alerts";

const activeTab = ref("rules");
const stations = ref<Station[]>([]);

// 规则
const rules = ref<AlertRule[]>([]);
const showRuleDialog = ref(false);
const ruleForm = reactive({
  station_id: null as number | null,
  alert_type: "WATER_LEVEL",
  alert_level: "BLUE",
  threshold_value: 0,
  comparison: ">",
  message_template: "{station_id} {alert_type} 达到 {actual_value}，超过预警阈值 {threshold_value}",
});

// 预警
const alerts = ref<Alert[]>([]);
const alertFilter = reactive({ resolved: null as boolean | null, level: "" });

const levelType = (l: string) => ({ BLUE: "", YELLOW: "warning", ORANGE: "warning", RED: "danger" }[l] || "info");
const levelLabel = (l: string) => ({ BLUE: "蓝色", YELLOW: "黄色", ORANGE: "橙色", RED: "红色" }[l] || l);
const typeLabel = (t: string) => ({ WATER_LEVEL: "水位", DISCHARGE: "流量", RAINFALL: "降雨" }[t] || t);
const formatTime = (t: string) => dayjs(t).format("YYYY-MM-DD HH:mm");

function getStationName(id: number) {
  return stations.value.find((s) => s.id === id)?.name || `站点#${id}`;
}

async function loadRules() {
  const res = await listAlertRules();
  rules.value = res.data;
}

async function loadAlerts() {
  const params: Record<string, any> = { limit: 100 };
  if (alertFilter.resolved !== null) params.is_resolved = alertFilter.resolved;
  if (alertFilter.level) params.alert_level = alertFilter.level;
  const res = await listAlerts(params);
  alerts.value = res.data;
}

async function handleCreateRule() {
  if (!ruleForm.station_id) {
    ElMessage.warning("请选择站点");
    return;
  }
  try {
    await createAlertRule({ ...ruleForm });
    ElMessage.success("规则创建成功");
    showRuleDialog.value = false;
    await loadRules();
  } catch {}
}

async function handleDeleteRule(row: AlertRule) {
  try {
    await deleteAlertRule(row.id);
    ElMessage.success("删除成功");
    await loadRules();
  } catch {}
}

async function handleResolve(row: Alert) {
  try {
    await resolveAlert(row.id);
    ElMessage.success("预警已解除");
    await loadAlerts();
  } catch {}
}

onMounted(async () => {
  const sRes = await listStations({ limit: 200 });
  stations.value = sRes.data;
  await Promise.all([loadRules(), loadAlerts()]);
});
</script>
