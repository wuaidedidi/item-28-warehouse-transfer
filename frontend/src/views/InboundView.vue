<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>入库登记</h1>
        <p>登记采购入库批次，保存后实时增加对应物资库存。</p>
      </div>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="query.keyword" clearable placeholder="搜索入库单号或物资" style="width: 260px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
        <el-button type="primary" :icon="Plus" @click="openDialog">新增入库</el-button>
      </div>

      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="recordNo" label="入库单号" width="180" fixed />
          <el-table-column prop="materialName" label="物资名称" min-width="150" show-overflow-tooltip />
          <el-table-column prop="supplierName" label="供应商" min-width="150" show-overflow-tooltip />
          <el-table-column prop="batchNo" label="批次号" width="130" />
          <el-table-column prop="quantity" label="入库数量" width="110" />
          <el-table-column prop="warehouseLocation" label="仓位" width="110" />
          <el-table-column prop="receiverName" label="登记人" width="130" />
          <el-table-column label="入库时间" width="170">
            <template #default="{ row }">{{ formatDateTime(row.inboundDate) }}</template>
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

    <el-dialog v-model="dialog.visible" title="新增入库登记" width="720px">
      <el-form ref="formRef" :model="dialog.form" :rules="rules" label-position="top">
        <div class="dialog-form two-col">
          <el-form-item label="物资" prop="materialId">
            <el-select v-model="dialog.form.materialId" filterable placeholder="请选择物资">
              <el-option v-for="item in materials" :key="item.id" :label="`${item.materialName}（库存 ${item.stockQty}）`" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="供应商" prop="supplierId">
            <el-select v-model="dialog.form.supplierId" clearable filterable placeholder="请选择供应商">
              <el-option v-for="item in suppliers" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="批次号" prop="batchNo">
            <el-input v-model.trim="dialog.form.batchNo" placeholder="请输入批次号" />
          </el-form-item>
          <el-form-item label="入库数量" prop="quantity">
            <el-input-number v-model="dialog.form.quantity" :min="1" style="width: 100%" />
          </el-form-item>
          <el-form-item label="入库单价" prop="unitPrice">
            <el-input-number v-model="dialog.form.unitPrice" :min="0" :precision="2" style="width: 100%" />
          </el-form-item>
          <el-form-item label="仓位" prop="warehouseLocation">
            <el-input v-model.trim="dialog.form.warehouseLocation" placeholder="请输入仓位" />
          </el-form-item>
          <el-form-item label="登记人" prop="receiverName">
            <el-input v-model.trim="dialog.form.receiverName" placeholder="请输入登记人" />
          </el-form-item>
          <el-form-item label="入库时间" prop="inboundDate">
            <el-date-picker v-model="dialog.form.inboundDate" type="datetime" placeholder="选择入库时间" style="width: 100%" />
          </el-form-item>
          <el-form-item label="备注" prop="remark" class="full">
            <el-input v-model.trim="dialog.form.remark" type="textarea" :rows="3" placeholder="请输入备注" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">保存入库</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Plus, Search } from 'lucide-vue-next'
import { inboundApi, materialApi, supplierApi } from '../api'
import { useAuthStore } from '../stores/auth'
import { formatDateTime } from '../utils/format'
import { showSuccess } from '../utils/request'

const auth = useAuthStore()
const loading = ref(false)
const saving = ref(false)
const rows = ref([])
const materials = ref([])
const suppliers = ref([])
const total = ref(0)
const formRef = ref()
const query = reactive({ page: 1, pageSize: 10, keyword: '' })
const dialog = reactive({ visible: false, form: {} })

const emptyForm = () => ({
  materialId: null,
  supplierId: null,
  batchNo: '',
  quantity: 1,
  unitPrice: 0,
  warehouseLocation: '',
  receiverName: auth.user?.displayName || '',
  inboundDate: new Date(),
  remark: ''
})

const rules = {
  materialId: [{ required: true, message: '请选择物资', trigger: 'change' }],
  quantity: [{ required: true, message: '请输入入库数量', trigger: 'change' }],
  receiverName: [{ required: true, message: '请输入登记人', trigger: 'blur' }],
  inboundDate: [{ required: true, message: '请选择入库时间', trigger: 'change' }]
}

const loadOptions = async () => {
  const [materialData, supplierData] = await Promise.all([
    materialApi.list({ page: 1, pageSize: 100 }),
    supplierApi.list()
  ])
  materials.value = materialData.list || []
  suppliers.value = supplierData.list || []
}

const loadData = async () => {
  loading.value = true
  try {
    const data = await inboundApi.list(query)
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
    await inboundApi.create(dialog.form)
    showSuccess('入库登记已保存')
    dialog.visible = false
    loadData()
    loadOptions()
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
