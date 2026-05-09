<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>仓储看板</h1>
        <p>聚合库存、调拨、盘点差异和热门物资，辅助仓库与项目团队快速判断重点事项。</p>
      </div>
      <el-button type="primary" :icon="RefreshCcw" :loading="loading" @click="loadData">刷新数据</el-button>
    </div>

    <section class="stats-grid">
      <div v-for="card in visibleCards" :key="card.label" class="stat-card">
        <component :is="card.icon" :size="22" />
        <span>{{ card.label }}</span>
        <strong>{{ card.value }}</strong>
      </div>
    </section>

    <section class="dashboard-grid">
      <div class="content-card chart-card">
        <div class="card-head">
          <h2>热门物资排行</h2>
          <span>按出库数量排序</span>
        </div>
        <div ref="chartRef" class="chart"></div>
      </div>

      <div class="content-card flow-card">
        <div class="card-head">
          <h2>核心业务链路</h2>
          <span>从入库到领用确认全程留痕</span>
        </div>
        <div class="flow-list">
          <div v-for="item in flowItems" :key="item.title" class="flow-item">
            <div class="flow-index">{{ item.index }}</div>
            <div>
              <strong>{{ item.title }}</strong>
              <p>{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import * as echarts from 'echarts'
import { AlertTriangle, Boxes, ClipboardList, Gauge, RefreshCcw } from 'lucide-vue-next'
import { dashboardApi } from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const loading = ref(false)
const stats = ref({
  totalStock: 0,
  lowStockCount: 0,
  todayTransferCount: 0,
  discrepancyCount: 0,
  popularMaterials: []
})
const chartRef = ref()
let chart

const cards = computed(() => [
  { label: '当前库存总量', value: stats.value.totalStock, icon: Boxes, roles: ['admin', 'warehouse', 'project', 'recipient'] },
  { label: '低库存物资数', value: stats.value.lowStockCount, icon: AlertTriangle, roles: ['admin', 'warehouse', 'project'] },
  { label: '今日调拨数', value: stats.value.todayTransferCount, icon: ClipboardList, roles: ['admin', 'warehouse', 'project', 'recipient'] },
  { label: '盘点差异数', value: stats.value.discrepancyCount, icon: Gauge, roles: ['admin', 'warehouse'] }
])

const visibleCards = computed(() => cards.value.filter((item) => auth.user?.role === 'admin' || item.roles.includes(auth.user?.role)))

const flowItems = [
  { index: '01', title: '采购入库', desc: '仓库登记批次、供应商与入库数量，同步刷新库存台账。' },
  { index: '02', title: '项目调拨', desc: '项目负责人提交申请，仓库管理员按库存情况审批。' },
  { index: '03', title: '出库领用', desc: '审批通过后生成出库记录，领用人员完成确认。' },
  { index: '04', title: '盘点调整', desc: '盘点差异形成调整记录，审核后更新库存。' }
]

const renderChart = () => {
  if (!chartRef.value) return
  chart = chart || echarts.init(chartRef.value)
  const names = stats.value.popularMaterials.map((item) => item.materialName)
  const values = stats.value.popularMaterials.map((item) => item.quantity)
  chart.setOption({
    grid: { left: 24, right: 16, top: 28, bottom: 26, containLabel: true },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'value', splitLine: { lineStyle: { color: '#eef2f3' } } },
    yAxis: { type: 'category', data: names, axisTick: { show: false } },
    series: [{
      type: 'bar',
      data: values,
      barWidth: 18,
      itemStyle: { borderRadius: [0, 6, 6, 0], color: '#0f766e' }
    }]
  })
}

const loadData = async () => {
  loading.value = true
  try {
    stats.value = await dashboardApi.stats()
    await nextTick()
    renderChart()
  } catch (error) {
  } finally {
    loading.value = false
  }
}

const resize = () => chart?.resize()

onMounted(() => {
  loadData()
  window.addEventListener('resize', resize)
})

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
})
</script>

<style scoped>
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.stat-card {
  min-height: 132px;
  display: grid;
  align-content: space-between;
  padding: 20px;
  border: 1px solid rgba(219, 230, 230, 0.95);
  border-radius: 8px;
  background: linear-gradient(180deg, #ffffff, #f7fbfa);
  box-shadow: 0 12px 30px rgba(18, 44, 52, 0.08);
}

.stat-card svg {
  color: var(--brand);
}

.stat-card span {
  color: var(--muted);
  font-size: 14px;
}

.stat-card strong {
  font-size: 34px;
  letter-spacing: 0;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(340px, 0.65fr);
  gap: 16px;
}

.chart-card,
.flow-card {
  padding: 20px;
}

.card-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.card-head h2 {
  margin: 0;
  font-size: 18px;
}

.card-head span {
  color: var(--muted);
  font-size: 13px;
}

.chart {
  height: 360px;
}

.flow-list {
  display: grid;
  gap: 12px;
}

.flow-item {
  display: grid;
  grid-template-columns: 46px minmax(0, 1fr);
  gap: 12px;
  align-items: start;
  padding: 14px;
  border-radius: 8px;
  background: var(--surface-soft);
}

.flow-index {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: var(--brand-soft);
  color: var(--brand-dark);
  font-weight: 800;
}

.flow-item strong {
  display: block;
}

.flow-item p {
  margin: 6px 0 0;
  color: var(--muted);
  line-height: 1.6;
}

@media (max-width: 1080px) {
  .stats-grid,
  .dashboard-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 680px) {
  .stats-grid,
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}
</style>
