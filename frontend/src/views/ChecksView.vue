<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>盘点登记</h1>
        <p>登记盘点任务并录入实盘数量，差异项会自动生成调整记录。</p>
      </div>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="query.keyword" clearable placeholder="搜索盘点单号或标题" style="width: 280px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
        <el-button type="primary" :icon="Plus" @click="openDialog">新增盘点</el-button>
      </div>
      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="checkNo" label="盘点单号" width="180" fixed />
          <el-table-column prop="checkTitle" label="盘点标题" min-width="170" show-overflow-tooltip />
          <el-table-column prop="checkScope" label="盘点范围" min-width="160" show-overflow-tooltip />
          <el-table-column prop="checkedByName" label="盘点人" width="140" />
          <el-table-column label="盘点时间" width="170">
            <template #default="{ row }">{{ formatDateTime(row.checkDate) }}</template>
          </el-table-column>
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag class="status-tag" :type="statusType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="remark" label="备注" min-width="180" show-overflow-tooltip />
        </el-table>
        <div class="table-footer">
          <el-pagination
            v-model:current-page="query.page"
            v-model:page-size="query.pageSize"
            layout="total, sizes, prev, pager, next"
            :page-sizes="[10, 20, 50]"
            :total="total"
            @size-change="loadData"
            @current-change="loadData"
          />
        </div>
      </div>
    </section>

    <el-dialog v-model="dialog.visible" title="新增盘点登记" width="780px">
      <el-form ref="formRef" :model="dialog.form" :rules="rules" label-position="top">
        <div class="dialog-form two-col">
          <el-form-item label="盘点标题" prop="checkTitle">
            <el-input v-model.trim="dialog.form.checkTitle" placeholder="请输入盘点标题" />
          </el-form-item>
          <el-form-item label="盘点范围" prop="checkScope">
            <el-input v-model.trim="dialog.form.checkScope" placeholder="如 A区、B区仓位" />
          </el-form-item>
          <el-form-item label="盘点时间" prop="checkDate">
            <el-date-picker v-model="dialog.form.checkDate" type="datetime" placeholder="选择盘点时间" style="width: 100%" />
          </el-form-item>
          <el-form-item label="备注" prop="remark">
            <el-input v-model.trim="dialog.form.remark" placeholder="请输入备注" />
          </el-form-item>
        </div>
      </el-form>

      <div class="check-items">
        <div class="item-head">
          <strong>实盘物资</strong>
          <el-button :icon="Plus" @click="addItem">添加物资</el-button>
        </div>
        <div v-for="(item, index) in dialog.form.items" :key="index" class="check-row">
          <el-select v-model="item.materialId" filterable placeholder="选择物资">
            <el-option v-for="material in materials" :key="material.id" :label="`${material.materialName}（账面 ${material.stockQty}）`" :value="material.id" />
          </el-select>
          <el-input-number v-model="item.countedQty" :min="0" style="width: 160px" />
          <el-button :icon="Trash2" @click="removeItem(index)">移除</el-button>
        </div>
      </div>

      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">生成盘点记录</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Plus, Search, Trash2 } from 'lucide-vue-next'
import { checkApi, materialApi } from '../api'
import { formatDateTime, statusType } from '../utils/format'
import { showError, showSuccess } from '../utils/request'

const loading = ref(false)
const saving = ref(false)
const rows = ref([])
const materials = ref([])
const total = ref(0)
const formRef = ref()
const query = reactive({ page: 1, pageSize: 10, keyword: '' })
const dialog = reactive({ visible: false, form: {} })

const emptyForm = () => ({
  checkTitle: '',
  checkScope: '',
  checkDate: new Date(),
  remark: '',
  items: [{ materialId: null, countedQty: 0 }]
})

const rules = {
  checkTitle: [{ required: true, message: '请输入盘点标题', trigger: 'blur' }],
  checkScope: [{ required: true, message: '请输入盘点范围', trigger: 'blur' }],
  checkDate: [{ required: true, message: '请选择盘点时间', trigger: 'change' }]
}

const loadOptions = async () => {
  const data = await materialApi.list({ page: 1, pageSize: 100 })
  materials.value = data.list || []
}

const loadData = async () => {
  loading.value = true
  try {
    const data = await checkApi.list(query)
    rows.value = data.list
    total.value = data.total
  } catch (error) {
  } finally {
    loading.value = false
  }
}

const openDialog = () => {
  dialog.form = emptyForm()
  dialog.visible = true
}

const addItem = () => {
  dialog.form.items.push({ materialId: null, countedQty: 0 })
}

const removeItem = (index) => {
  if (dialog.form.items.length === 1) {
    showError('至少保留一条实盘物资')
    return
  }
  dialog.form.items.splice(index, 1)
}

const submit = async () => {
  await formRef.value.validate()
  if (dialog.form.items.some((item) => !item.materialId)) {
    showError('请选择实盘物资')
    return
  }
  saving.value = true
  try {
    await checkApi.create(dialog.form)
    showSuccess('盘点记录已生成')
    dialog.visible = false
    loadData()
  } catch (error) {
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadOptions()
  loadData()
})
</script>

<style scoped>
.check-items {
  display: grid;
  gap: 10px;
  margin-top: 14px;
}

.item-head,
.check-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.item-head {
  justify-content: space-between;
}

.check-row .el-select {
  flex: 1;
}

@media (max-width: 720px) {
  .check-row {
    align-items: stretch;
    flex-direction: column;
  }

  .check-row .el-input-number {
    width: 100% !important;
  }
}
</style>
