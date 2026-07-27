<template>
  <div class="data-import">
    <div class="page-header">
      <h2>数据导入</h2>
    </div>

    <el-card style="max-width: 720px">
      <el-steps :active="step" align-center style="margin-bottom: 32px">
        <el-step title="选择文件" />
        <el-step title="字段映射" />
        <el-step title="预览确认" />
        <el-step title="完成导入" />
      </el-steps>

      <!-- Step 1: 选择文件 -->
      <div v-if="step === 0">
        <el-form label-width="120px">
          <el-form-item label="目标站点">
            <el-select v-model="stationId" placeholder="选择站点" filterable>
              <el-option
                v-for="s in stations"
                :key="s.id"
                :label="`${s.code} - ${s.name}`"
                :value="s.id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="数据类型">
            <el-select v-model="dataType">
              <el-option label="水位" value="water_level" />
              <el-option label="流量" value="discharge" />
              <el-option label="降雨" value="rainfall" />
            </el-select>
          </el-form-item>
          <el-form-item label="数据文件">
            <el-upload
              :auto-upload="false"
              :limit="1"
              accept=".csv"
              :on-change="handleFileChange"
              :on-remove="() => (file = null)"
            >
              <el-button type="primary">
                <el-icon><Upload /></el-icon>
                选择 CSV 文件
              </el-button>
              <template #tip>
                <div class="el-upload__tip">支持 CSV 格式，列名为 time, value, quality (可选)</div>
              </template>
            </el-upload>
          </el-form-item>
        </el-form>
        <el-button type="primary" :disabled="!file || !stationId" @click="step = 1">
          下一步
        </el-button>
      </div>

      <!-- Step 2: 预览 -->
      <div v-if="step === 1">
        <el-alert
          title="请确认数据字段映射正确"
          type="info"
          show-icon
          :closable="false"
          style="margin-bottom: 16px"
        />
        <p>文件: {{ file?.name }}</p>
        <p>站点ID: {{ stationId }}, 类型: {{ dataType }}</p>
        <el-table :data="preview" max-height="300" stripe size="small" style="margin-top: 16px">
          <el-table-column prop="time" label="时间" />
          <el-table-column prop="value" label="数值" />
          <el-table-column prop="quality" label="质量标记" />
        </el-table>
        <div style="margin-top: 16px">
          <el-button @click="step = 0">上一步</el-button>
          <el-button type="primary" @click="doImport">确认导入</el-button>
        </div>
      </div>

      <!-- Step 3: 结果 -->
      <div v-if="step === 2">
        <el-result
          :icon="importResult.errors?.length ? 'warning' : 'success'"
          :title="`导入完成: 成功 ${importResult.imported} 条, 跳过 ${importResult.skipped} 条`"
        >
          <template #extra>
            <el-button type="primary" @click="resetImport">继续导入</el-button>
          </template>
        </el-result>
        <div v-if="importResult.errors?.length" style="margin-top: 16px">
          <el-alert
            v-for="(err, i) in importResult.errors.slice(0, 10)"
            :key="i"
            :title="err"
            type="warning"
            show-icon
            :closable="false"
            style="margin-bottom: 4px"
          />
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { ElMessage } from "element-plus";
import { listStations, type Station } from "@/api/stations";
import { importCSV } from "@/api/observations";

const step = ref(0);
const stations = ref<Station[]>([]);
const stationId = ref<number | null>(null);
const dataType = ref("water_level");
const file = ref<File | null>(null);
const preview = ref<any[]>([]);
const importResult = ref({ imported: 0, skipped: 0, errors: [] as string[] });

async function loadStations() {
  const res = await listStations({ limit: 100 });
  stations.value = res.data;
}

function handleFileChange(uploadFile: any) {
  file.value = uploadFile.raw;

  // 读取前5行作为预览
  const reader = new FileReader();
  reader.onload = (e) => {
    const text = e.target?.result as string;
    const lines = text.split("\n").filter(Boolean);
    const headers = lines[0].split(",");
    preview.value = lines.slice(1, 6).map((line) => {
      const cols = line.split(",");
      const row: Record<string, string> = {};
      headers.forEach((h, i) => (row[h.trim()] = cols[i]?.trim() || ""));
      return row;
    });
  };
  reader.readAsText(uploadFile.raw);
}

async function doImport() {
  if (!file.value || !stationId.value) return;
  const formData = new FormData();
  formData.append("file", file.value);

  try {
    const res = await importCSV(formData, {
      data_type: dataType.value,
      station_id: stationId.value,
    });
    importResult.value = res.data;
    step.value = 2;
  } catch {}
}

function resetImport() {
  step.value = 0;
  file.value = null;
  importResult.value = { imported: 0, skipped: 0, errors: [] };
}

onMounted(() => loadStations());
</script>
