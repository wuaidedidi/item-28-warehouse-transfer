<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>库存预警</h1>
        <p>自动识别低于阈值的物资，辅助仓库及时补货。</p>
      </div>
      <el-button type="primary" :icon="RefreshCcw" :loading="loading" @click="loadData">刷新预警</el-button>
    </div>

    <section class="content-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model.trim="query.keyword" clearable placeholder="搜索物资名称或编码" style="width: 280px" @keyup.enter="loadData" />
          <el-button :icon="Search" @click="loadData">查询</el-button>
        </div>
      </div>
      <div class="table-wrap">
        <el-table v-loading="loading" :data="rows" stripe border>
          <el-table-column prop="materialName" label="物资名称" min-width="170" fixed show-overflow-tooltip />
          <el-table-column prop="warningLevel" label="预警类型" width="120" />
          <el-table-column prop="currentQty" label="当前库存" width="110" />
          <el-table-column prop="thresholdQty" label="预警阈值" width="110" />
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag class="status-tag" :type="statusType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="更新时间" width="170">
            <template #default="{ row }">{{ formatDateTime(row.createdAt) }}</template>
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
import { RefreshCcw, Search } from 'lucide-vue-next'
import { warningApi } from '../api'
import { formatDateTime, statusType } from '../utils/format'

const loading = ref(false)
const rows = ref([])
const total = ref(0)
const query = reactive({ page: 1, pageSize: 10, keyword: '' })

const loadData = async () => {
  loading.value = true
  try {
    const data = await warningApi.list(query)
    rows.value = data.list
    total.value = data.total
  } catch (error) {
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>
