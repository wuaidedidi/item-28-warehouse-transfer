<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>差异记录</h1>
        <p>盘点差异进入审核，批准后将按实盘数量修正库存。</p>
      </div>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="query.keyword" clearable placeholder="搜索调整单号或物资" style="width: 280px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
      </div>
      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="adjustmentNo" label="调整单号" width="190" fixed />
          <el-table-column prop="materialName" label="物资名称" min-width="160" show-overflow-tooltip />
          <el-table-column prop="expectedQty" label="账面数量" width="110" />
          <el-table-column prop="countedQty" label="实盘数量" width="110" />
          <el-table-column label="差异数量" width="110">
            <template #default="{ row }">
              <span :class="row.differenceQty >= 0 ? 'diff-up' : 'diff-down'">{{ row.differenceQty }}</span>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag class="status-tag" :type="statusType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="reviewedByName" label="审核人" width="140" />
          <el-table-column label="审核时间" width="170">
            <template #default="{ row }">{{ formatDateTime(row.reviewedAt) }}</template>
          </el-table-column>
          <el-table-column prop="remark" label="备注" min-width="180" show-overflow-tooltip />
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <template v-if="row.status === '待审核'">
                <el-button link type="success" :icon="Check" @click="review(row, '已批准')">批准</el-button>
                <el-button link type="danger" :icon="X" @click="review(row, '已拒绝')">拒绝</el-button>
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
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Check, Search, X } from 'lucide-vue-next'
import { adjustmentApi } from '../api'
import { formatDateTime, statusType } from '../utils/format'
import { showSuccess } from '../utils/request'

const loading = ref(false)
const rows = ref([])
const total = ref(0)
const query = reactive({ page: 1, pageSize: 10, keyword: '' })

const loadData = async () => {
  loading.value = true
  try {
    const data = await adjustmentApi.list(query)
    rows.value = data.list
    total.value = data.total
  } catch (error) {
  } finally {
    loading.value = false
  }
}

const review = async (row, status) => {
  try {
    await adjustmentApi.review(row.id, { status, remark: status === '已批准' ? '差异已审核并调整库存' : '差异未通过审核' })
    showSuccess(status === '已批准' ? '调整记录已批准' : '调整记录已拒绝')
    loadData()
  } catch (error) {
  }
}

onMounted(loadData)
</script>

<style scoped>
.diff-up {
  color: var(--brand-dark);
  font-weight: 750;
}

.diff-down {
  color: var(--danger);
  font-weight: 750;
}

.muted-action {
  color: var(--muted);
}
</style>
