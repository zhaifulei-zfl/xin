<template>
  <div class="station-page">
    <div class="page-header">
      <h2>站点管理</h2>
    </div>

    <div class="table-toolbar">
      <div>
        <el-input
          v-model="searchText"
          placeholder="搜索站点名称或编码"
          clearable
          style="width: 280px"
          @input="loadData"
        />
        <el-select
          v-model="filterType"
          placeholder="站点类型"
          clearable
          style="width: 160px; margin-left: 12px"
          @change="loadData"
        >
          <el-option label="水文站" value="HYDROLOGIC" />
          <el-option label="气象站" value="METEOROLOGIC" />
          <el-option label="雨量站" value="RAINFALL" />
        </el-select>
      </div>
      <el-button type="primary" @click="openDialog(null)">
        <el-icon><Plus /></el-icon>
        新建站点
      </el-button>
    </div>

    <el-table :data="tableData" stripe v-loading="loading">
      <el-table-column prop="code" label="编码" width="120" />
      <el-table-column prop="name" label="名称" min-width="160" />
      <el-table-column prop="type" label="类型" width="100">
        <template #default="{ row }">
          {{ typeLabel(row.type) }}
        </template>
      </el-table-column>
      <el-table-column prop="river" label="河流" width="120" />
      <el-table-column prop="basin" label="流域" width="120" />
      <el-table-column prop="longitude" label="经度" width="100" />
      <el-table-column prop="latitude" label="纬度" width="100" />
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
            {{ row.is_active ? "启用" : "停用" }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" size="small" @click="openDialog(row)">编辑</el-button>
          <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingStation ? '编辑站点' : '新建站点'"
      width="560px"
    >
      <el-form :model="form" label-width="100px">
        <el-form-item label="站点编码" required>
          <el-input v-model="form.code" :disabled="!!editingStation" />
        </el-form-item>
        <el-form-item label="站点名称" required>
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="站点类型" required>
          <el-select v-model="form.type" style="width: 100%">
            <el-option label="水文站" value="HYDROLOGIC" />
            <el-option label="气象站" value="METEOROLOGIC" />
            <el-option label="雨量站" value="RAINFALL" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属河流">
          <el-input v-model="form.river" />
        </el-form-item>
        <el-form-item label="所属流域">
          <el-input v-model="form.basin" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="经度" required>
              <el-input-number v-model="form.longitude" :step="0.01" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="纬度" required>
              <el-input-number v-model="form.latitude" :step="0.01" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="高程 (m)">
          <el-input-number v-model="form.elevation" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import {
  listStations,
  createStation,
  updateStation,
  deleteStation,
  type Station,
} from "@/api/stations";

const tableData = ref<Station[]>([]);
const loading = ref(false);
const searchText = ref("");
const filterType = ref("");
const dialogVisible = ref(false);
const editingStation = ref<Station | null>(null);

const defaultForm = {
  code: "",
  name: "",
  type: "HYDROLOGIC",
  river: null as string | null,
  basin: null as string | null,
  longitude: 0,
  latitude: 0,
  elevation: null as number | null,
  is_active: true,
};

const form = ref({ ...defaultForm });

const typeLabel = (t: string) => ({ HYDROLOGIC: "水文站", METEOROLOGIC: "气象站", RAINFALL: "雨量站" }[t] || t);

async function loadData() {
  loading.value = true;
  try {
    const params: Record<string, any> = { limit: 100 };
    if (searchText.value) params.search = searchText.value;
    if (filterType.value) params.type = filterType.value;
    const res = await listStations(params);
    tableData.value = res.data;
  } finally {
    loading.value = false;
  }
}

function openDialog(row: Station | null) {
  editingStation.value = row;
  if (row) {
    form.value = {
      code: row.code,
      name: row.name,
      type: row.type,
      river: row.river,
      basin: row.basin,
      longitude: row.longitude,
      latitude: row.latitude,
      elevation: row.elevation,
      is_active: row.is_active,
    };
  } else {
    form.value = { ...defaultForm };
  }
  dialogVisible.value = true;
}

async function handleSave() {
  if (!form.value.code || !form.value.name) {
    ElMessage.warning("请填写必填项");
    return;
  }
  try {
    if (editingStation.value) {
      await updateStation(editingStation.value.id, form.value);
      ElMessage.success("更新成功");
    } else {
      await createStation(form.value);
      ElMessage.success("创建成功");
    }
    dialogVisible.value = false;
    await loadData();
  } catch {}
}

async function handleDelete(row: Station) {
  try {
    await ElMessageBox.confirm(`确定要删除站点 "${row.name}" 吗？`, "确认删除", {
      type: "warning",
    });
    await deleteStation(row.id);
    ElMessage.success("删除成功");
    await loadData();
  } catch {}
}

onMounted(() => loadData());
</script>
