<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>供应商档案</h1>
        <p>维护物资采购来源、联系人和备注信息，支撑入库登记选择。</p>
      </div>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="keyword" clearable placeholder="搜索供应商名称" style="width: 260px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
        <el-button type="primary" :icon="Plus" @click="openDialog()">新增供应商</el-button>
      </div>

      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="name" label="供应商名称" min-width="170" show-overflow-tooltip />
          <el-table-column prop="contactName" label="联系人" width="120" />
          <el-table-column prop="contactPhone" label="联系电话" width="140" />
          <el-table-column prop="address" label="地址" min-width="180" show-overflow-tooltip />
          <el-table-column prop="notes" label="备注" min-width="180" show-overflow-tooltip />
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" :icon="Pencil" @click="openDialog(row)">编辑</el-button>
              <el-button link type="danger" :icon="Trash2" @click="remove(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </section>

    <el-dialog v-model="dialog.visible" :title="dialog.form.id ? '编辑供应商' : '新增供应商'" width="640px">
      <el-form ref="formRef" :model="dialog.form" :rules="rules" label-position="top">
        <div class="dialog-form two-col">
          <el-form-item label="供应商名称" prop="name">
            <el-input v-model.trim="dialog.form.name" placeholder="请输入供应商名称" />
          </el-form-item>
          <el-form-item label="联系人" prop="contactName">
            <el-input v-model.trim="dialog.form.contactName" placeholder="请输入联系人" />
          </el-form-item>
          <el-form-item label="联系电话" prop="contactPhone">
            <el-input v-model.trim="dialog.form.contactPhone" placeholder="可选，填写后需格式正确" />
          </el-form-item>
          <el-form-item label="地址" prop="address">
            <el-input v-model.trim="dialog.form.address" placeholder="请输入地址" />
          </el-form-item>
          <el-form-item label="备注" prop="notes" class="full">
            <el-input v-model.trim="dialog.form.notes" type="textarea" :rows="3" placeholder="请输入备注" />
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
import { onMounted, reactive, ref } from 'vue'
import { ElMessageBox } from 'element-plus'
import { Pencil, Plus, Search, Trash2 } from 'lucide-vue-next'
import { supplierApi } from '../api'
import { showSuccess } from '../utils/request'

const loading = ref(false)
const saving = ref(false)
const rows = ref([])
const keyword = ref('')
const formRef = ref()
const dialog = reactive({ visible: false, form: {} })

const emptyForm = () => ({ id: null, name: '', contactName: '', contactPhone: '', address: '', notes: '' })

const validatePhone = (rule, value, callback) => {
  if (!value) return callback()
  if (!/^1?\d{6,20}$/.test(value)) return callback(new Error('联系电话格式不正确'))
  callback()
}

const rules = {
  name: [{ required: true, message: '请输入供应商名称', trigger: 'blur' }],
  contactPhone: [{ validator: validatePhone, trigger: 'blur' }]
}

const loadData = async () => {
  loading.value = true
  try {
    const data = await supplierApi.list({ keyword: keyword.value })
    rows.value = data.list || []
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
      await supplierApi.update(dialog.form.id, dialog.form)
      showSuccess('供应商已更新')
    } else {
      await supplierApi.create(dialog.form)
      showSuccess('供应商已创建')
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
    await ElMessageBox.confirm(`确认删除供应商「${row.name}」吗？`, '删除供应商', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await supplierApi.remove(row.id)
    showSuccess('供应商已删除')
    loadData()
  } catch (error) {
  }
}

onMounted(loadData)
</script>
