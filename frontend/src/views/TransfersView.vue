<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>调拨申请</h1>
        <p>项目提交物资调拨申请，仓库根据库存审批并生成出库记录。</p>
      </div>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="query.keyword" clearable placeholder="搜索单号、项目或物资" style="width: 280px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
        <el-button type="primary" :icon="Plus" @click="openDialog">提交申请</el-button>
      </div>

      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="requestNo" label="申请单号" width="180" fixed />
          <el-table-column prop="projectName" label="项目名称" min-width="150" show-overflow-tooltip />
          <el-table-column prop="materialName" label="物资名称" min-width="150" show-overflow-tooltip />
          <el-table-column prop="quantity" label="申请数量" width="110" />
          <el-table-column prop="requestedByName" label="申请人" width="140" />
          <el-table-column prop="recipientName" label="领用人" width="130" />
          <el-table-column prop="usageScene" label="使用场景" min-width="150" show-overflow-tooltip />
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag class="status-tag" :type="statusType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="创建时间" width="170">
            <template #default="{ row }">{{ formatDateTime(row.createdAt) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="190" fixed="right">
            <template #default="{ row }">
              <template v-if="canReview && row.status === '待审批'">
                <el-button link type="success" :icon="Check" @click="approve(row)">批准</el-button>
                <el-button link type="danger" :icon="X" @click="openReject(row)">拒绝</el-button>
              </template>
              <span v-else class="muted-action">-</span>
            </template>
          </el-table-column>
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

    <el-dialog v-model="dialog.visible" title="提交调拨申请" width="680px">
      <el-form ref="formRef" :model="dialog.form" :rules="rules" label-position="top">
        <div class="dialog-form two-col">
          <el-form-item label="项目名称" prop="projectName">
            <el-input v-model.trim="dialog.form.projectName" placeholder="请输入项目名称" />
          </el-form-item>
          <el-form-item label="物资" prop="materialId">
            <el-select v-model="dialog.form.materialId" filterable placeholder="请选择物资">
              <el-option v-for="item in materials" :key="item.id" :label="`${item.materialName}（库存 ${item.stockQty}）`" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="申请数量" prop="quantity">
            <el-input-number v-model="dialog.form.quantity" :min="1" style="width: 100%" />
          </el-form-item>
          <el-form-item label="领用人" prop="recipientName">
            <el-input v-model.trim="dialog.form.recipientName" placeholder="请输入领用人" />
          </el-form-item>
          <el-form-item label="使用场景" prop="usageScene" class="full">
            <el-input v-model.trim="dialog.form.usageScene" placeholder="请输入使用场景" />
          </el-form-item>
          <el-form-item label="申请原因" prop="reason" class="full">
            <el-input v-model.trim="dialog.form.reason" type="textarea" :rows="3" placeholder="请输入申请原因" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">提交申请</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="rejectDialog.visible" title="拒绝调拨申请" width="480px">
      <el-form :model="rejectDialog" label-position="top">
        <el-form-item label="拒绝原因" required>
          <el-input v-model.trim="rejectDialog.reason" type="textarea" :rows="4" placeholder="请输入拒绝原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rejectDialog.visible = false">取消</el-button>
        <el-button type="danger" :loading="saving" @click="reject">确认拒绝</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { Check, Plus, Search, X } from 'lucide-vue-next'
import { materialApi, transferApi } from '../api'
import { useAuthStore } from '../stores/auth'
import { formatDateTime, statusType } from '../utils/format'
import { showError, showSuccess } from '../utils/request'

const auth = useAuthStore()
const canReview = computed(() => ['admin', 'warehouse'].includes(auth.user?.role))
const loading = ref(false)
const saving = ref(false)
const rows = ref([])
const materials = ref([])
const total = ref(0)
const formRef = ref()
const query = reactive({ page: 1, pageSize: 10, keyword: '' })
const dialog = reactive({ visible: false, form: {} })
const rejectDialog = reactive({ visible: false, row: null, reason: '' })

const emptyForm = () => ({
  projectName: '',
  materialId: null,
  quantity: 1,
  recipientName: auth.user?.displayName || '',
  usageScene: '',
  reason: ''
})

const rules = {
  projectName: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  materialId: [{ required: true, message: '请选择物资', trigger: 'change' }],
  quantity: [{ required: true, message: '请输入申请数量', trigger: 'change' }],
  recipientName: [{ required: true, message: '请输入领用人', trigger: 'blur' }],
  usageScene: [{ required: true, message: '请输入使用场景', trigger: 'blur' }]
}

const loadOptions = async () => {
  const data = await materialApi.list({ page: 1, pageSize: 100 })
  materials.value = data.list || []
}

const loadData = async () => {
  loading.value = true
  try {
    const data = await transferApi.list(query)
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

const submit = async () => {
  await formRef.value.validate()
  saving.value = true
  try {
    await transferApi.create(dialog.form)
    showSuccess('调拨申请已提交')
    dialog.visible = false
    loadData()
  } catch (error) {
  } finally {
    saving.value = false
  }
}

const approve = async (row) => {
  saving.value = true
  try {
    await transferApi.review(row.id, { status: '已批准' })
    showSuccess('调拨申请已批准')
    loadData()
    loadOptions()
  } catch (error) {
  } finally {
    saving.value = false
  }
}

const openReject = (row) => {
  rejectDialog.row = row
  rejectDialog.reason = ''
  rejectDialog.visible = true
}

const reject = async () => {
  if (!rejectDialog.reason) {
    showError('请输入拒绝原因')
    return
  }
  saving.value = true
  try {
    await transferApi.review(rejectDialog.row.id, { status: '已拒绝', rejectedReason: rejectDialog.reason })
    showSuccess('调拨申请已拒绝')
    rejectDialog.visible = false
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
.muted-action {
  color: var(--muted);
}
</style>
