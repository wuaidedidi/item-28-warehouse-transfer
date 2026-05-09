<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>库存台账</h1>
        <p>维护物资基础信息、供应商、库存阈值和仓位位置。</p>
      </div>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="query.keyword" clearable placeholder="搜索编码、名称或分类" style="width: 260px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
        <div class="toolbar-right">
          <el-button v-if="canManage" type="primary" :icon="Plus" @click="openDialog()">新增物资</el-button>
        </div>
      </div>

      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="materialCode" label="物资编码" width="130" fixed />
          <el-table-column prop="materialName" label="物资名称" min-width="160" show-overflow-tooltip />
          <el-table-column prop="category" label="分类" width="110" />
          <el-table-column prop="spec" label="规格" min-width="120" show-overflow-tooltip />
          <el-table-column prop="unit" label="单位" width="80" />
          <el-table-column prop="supplierName" label="供应商" min-width="150" show-overflow-tooltip />
          <el-table-column prop="stockQty" label="当前库存" width="110" />
          <el-table-column prop="minStockQty" label="预警阈值" width="110" />
          <el-table-column prop="location" label="仓位" width="110" />
          <el-table-column label="状态" width="90">
            <template #default="{ row }">
              <el-tag class="status-tag" :type="row.status === '启用' ? 'success' : 'info'">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column v-if="canManage" label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" :icon="Pencil" @click="openDialog(row)">编辑</el-button>
              <el-button link type="danger" :icon="Trash2" @click="remove(row)">删除</el-button>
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

    <el-dialog v-model="dialog.visible" :title="dialog.form.id ? '编辑物资' : '新增物资'" width="720px">
      <el-form ref="formRef" :model="dialog.form" :rules="rules" label-position="top">
        <div class="dialog-form two-col">
          <el-form-item label="物资编码" prop="materialCode">
            <el-input v-model.trim="dialog.form.materialCode" :disabled="Boolean(dialog.form.id)" placeholder="如 MAT-001" />
          </el-form-item>
          <el-form-item label="物资名称" prop="materialName">
            <el-input v-model.trim="dialog.form.materialName" placeholder="请输入物资名称" />
          </el-form-item>
          <el-form-item label="分类" prop="category">
            <el-input v-model.trim="dialog.form.category" placeholder="如 电气、劳保" />
          </el-form-item>
          <el-form-item label="规格" prop="spec">
            <el-input v-model.trim="dialog.form.spec" placeholder="请输入规格" />
          </el-form-item>
          <el-form-item label="单位" prop="unit">
            <el-input v-model.trim="dialog.form.unit" placeholder="如 个、米、套" />
          </el-form-item>
          <el-form-item label="供应商" prop="supplierId">
            <el-select v-model="dialog.form.supplierId" clearable placeholder="请选择供应商">
              <el-option v-for="item in suppliers" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="当前库存" prop="stockQty">
            <el-input-number v-model="dialog.form.stockQty" :min="0" style="width: 100%" />
          </el-form-item>
          <el-form-item label="预警阈值" prop="minStockQty">
            <el-input-number v-model="dialog.form.minStockQty" :min="0" style="width: 100%" />
          </el-form-item>
          <el-form-item label="仓位" prop="location">
            <el-input v-model.trim="dialog.form.location" placeholder="如 A-01" />
          </el-form-item>
          <el-form-item label="参考单价" prop="costPrice">
            <el-input-number v-model="dialog.form.costPrice" :min="0" :precision="2" style="width: 100%" />
          </el-form-item>
          <el-form-item label="状态" prop="status" class="full">
            <el-radio-group v-model="dialog.form.status">
              <el-radio-button label="启用" />
              <el-radio-button label="停用" />
            </el-radio-group>
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessageBox } from 'element-plus'
import { Pencil, Plus, Search, Trash2 } from 'lucide-vue-next'
import { materialApi, supplierApi } from '../api'
import { useAuthStore } from '../stores/auth'
import { showSuccess } from '../utils/request'

const auth = useAuthStore()
const canManage = computed(() => ['admin', 'warehouse'].includes(auth.user?.role))
const loading = ref(false)
const saving = ref(false)
const rows = ref([])
const suppliers = ref([])
const total = ref(0)
const formRef = ref()
const query = reactive({ page: 1, pageSize: 10, keyword: '' })
const dialog = reactive({
  visible: false,
  form: {}
})

const emptyForm = () => ({
  id: null,
  materialCode: '',
  materialName: '',
  category: '',
  spec: '',
  unit: '',
  supplierId: null,
  stockQty: 0,
  minStockQty: 10,
  location: '',
  costPrice: 0,
  status: '启用'
})

const rules = {
  materialCode: [{ required: true, message: '请输入物资编码', trigger: 'blur' }],
  materialName: [{ required: true, message: '请输入物资名称', trigger: 'blur' }],
  category: [{ required: true, message: '请输入分类', trigger: 'blur' }],
  unit: [{ required: true, message: '请输入单位', trigger: 'blur' }],
  stockQty: [{ required: true, message: '请输入当前库存', trigger: 'change' }],
  minStockQty: [{ required: true, message: '请输入预警阈值', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
}

const loadSuppliers = async () => {
  const data = await supplierApi.list()
  suppliers.value = data.list || []
}

const loadData = async () => {
  loading.value = true
  try {
    const data = await materialApi.list(query)
    rows.value = data.list
    total.value = data.total
  } catch (error) {
  } finally {
    loading.value = false
  }
}

const openDialog = (row) => {
  dialog.form = row ? { ...row } : emptyForm()
  dialog.visible = true
}

const submit = async () => {
  await formRef.value.validate()
  saving.value = true
  try {
    if (dialog.form.id) {
      await materialApi.update(dialog.form.id, dialog.form)
      showSuccess('物资已更新')
    } else {
      await materialApi.create(dialog.form)
      showSuccess('物资已创建')
    }
    dialog.visible = false
    loadData()
  } catch (error) {
  } finally {
    saving.value = false
  }
}

const remove = async (row) => {
  try {
    await ElMessageBox.confirm(`确认删除物资「${row.materialName}」吗？`, '删除物资', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await materialApi.remove(row.id)
    showSuccess('物资已删除')
    loadData()
  } catch (error) {
  }
}

onMounted(() => {
  loadSuppliers()
  loadData()
})
</script>
