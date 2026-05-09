<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>出库领用</h1>
        <p>查看调拨审批后生成的出库记录，完成领用确认。</p>
      </div>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="query.keyword" clearable placeholder="搜索出库单号或物资" style="width: 280px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
      </div>
      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="outboundNo" label="出库单号" width="180" fixed />
          <el-table-column prop="materialName" label="物资名称" min-width="150" show-overflow-tooltip />
          <el-table-column prop="quantity" label="出库数量" width="110" />
          <el-table-column prop="recipientName" label="领用人" width="130" />
          <el-table-column prop="warehouseAdminName" label="仓库经办" width="140" />
          <el-table-column label="出库时间" width="170">
            <template #default="{ row }">{{ formatDateTime(row.outboundDate) }}</template>
          </el-table-column>
          <el-table-column label="确认时间" width="170">
            <template #default="{ row }">{{ formatDateTime(row.confirmedAt) }}</template>
          </el-table-column>
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag class="status-tag" :type="statusType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="remark" label="备注" min-width="180" show-overflow-tooltip />
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button v-if="row.status === '待确认'" link type="primary" :icon="CheckCircle" @click="openConfirm(row)">确认领用</el-button>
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

    <el-dialog v-model="confirmDialog.visible" title="确认领用" width="480px">
      <el-form label-position="top">
        <el-form-item label="确认备注">
          <el-input v-model.trim="confirmDialog.remark" type="textarea" :rows="4" placeholder="可填写领用确认备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="confirmDialog.visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="confirm">确认领用</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { CheckCircle, Search } from 'lucide-vue-next'
import { outboundApi } from '../api'
import { formatDateTime, statusType } from '../utils/format'
import { showSuccess } from '../utils/request'

const loading = ref(false)
const saving = ref(false)
const rows = ref([])
const total = ref(0)
const query = reactive({ page: 1, pageSize: 10, keyword: '' })
const confirmDialog = reactive({ visible: false, row: null, remark: '' })

const loadData = async () => {
  loading.value = true
  try {
    const data = await outboundApi.list(query)
    rows.value = data.list
    total.value = data.total
  } catch (error) {
  } finally {
    loading.value = false
  }
}

const openConfirm = (row) => {
  confirmDialog.row = row
  confirmDialog.remark = ''
  confirmDialog.visible = true
}

const confirm = async () => {
  saving.value = true
  try {
    await outboundApi.confirm(confirmDialog.row.id, { remark: confirmDialog.remark })
    showSuccess('领用确认完成')
    confirmDialog.visible = false
    loadData()
  } catch (error) {
  } finally {
    saving.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.muted-action {
  color: var(--muted);
}
</style>
