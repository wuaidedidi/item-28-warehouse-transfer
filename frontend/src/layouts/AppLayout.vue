<template>
  <div class="app-layout">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">仓</div>
        <div>
          <strong>物资调拨平台</strong>
          <span>项目仓储协同</span>
        </div>
      </div>

      <nav class="side-menu">
        <RouterLink
          v-for="item in visibleMenus"
          :key="item.path"
          class="menu-item"
          :class="{ active: route.path === item.path }"
          :to="item.path"
        >
          <component :is="item.icon" :size="18" />
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>
    </aside>

    <main class="main-area">
      <header class="topbar">
        <div>
          <div class="topbar-title">{{ currentTitle }}</div>
          <div class="topbar-subtitle">{{ roleLabel }} · {{ auth.user?.displayName || '未登录' }}</div>
        </div>
        <div class="top-actions">
          <el-button :icon="UserRound" plain @click="router.push('/profile')">个人中心</el-button>
          <el-button :icon="LogOut" type="primary" @click="handleLogout">退出</el-button>
        </div>
      </header>

      <section class="page-content">
        <RouterView />
      </section>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import {
  Boxes,
  ClipboardCheck,
  Gauge,
  LogOut,
  PackageCheck,
  PackagePlus,
  RefreshCcw,
  ShieldAlert,
  Truck,
  UserRound,
  UsersRound
} from 'lucide-vue-next'
import { useAuthStore, roleLabels } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const menus = [
  { path: '/dashboard', label: '仓储看板', icon: Gauge, roles: ['admin', 'warehouse', 'project', 'recipient'] },
  { path: '/materials', label: '库存台账', icon: Boxes, roles: ['admin', 'warehouse', 'project', 'recipient'] },
  { path: '/inbounds', label: '入库登记', icon: PackagePlus, roles: ['admin', 'warehouse'] },
  { path: '/transfers', label: '调拨申请', icon: RefreshCcw, roles: ['admin', 'warehouse', 'project', 'recipient'] },
  { path: '/outbounds', label: '出库领用', icon: Truck, roles: ['admin', 'warehouse', 'project', 'recipient'] },
  { path: '/warnings', label: '库存预警', icon: ShieldAlert, roles: ['admin', 'warehouse'] },
  { path: '/checks', label: '盘点登记', icon: ClipboardCheck, roles: ['admin', 'warehouse'] },
  { path: '/adjustments', label: '差异记录', icon: PackageCheck, roles: ['admin', 'warehouse'] },
  { path: '/suppliers', label: '供应商档案', icon: UsersRound, roles: ['admin', 'warehouse'] }
]

const visibleMenus = computed(() => menus.filter((item) => auth.user?.role === 'admin' || item.roles.includes(auth.user?.role)))
const currentTitle = computed(() => menus.find((item) => item.path === route.path)?.label || '项目物资仓储与调拨平台')
const roleLabel = computed(() => roleLabels[auth.user?.role] || '未登录')

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确认退出当前账号吗？', '退出登录', {
      confirmButtonText: '退出',
      cancelButtonText: '取消',
      type: 'warning'
    })
    auth.logout()
    router.replace('/login')
  } catch (error) {
  }
}
</script>

<style scoped>
.app-layout {
  display: flex;
  align-items: flex-start;
  min-height: 100vh;
  width: 100%;
}

.sidebar {
  position: sticky;
  top: 0;
  width: 248px;
  min-height: 100vh;
  padding: 18px 14px;
  background: linear-gradient(180deg, #0f2f37, #153f42);
  color: #edf7f5;
  box-shadow: 10px 0 28px rgba(12, 41, 48, 0.14);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 8px 22px;
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 8px;
  background: #18a99d;
  color: #fff;
  font-weight: 800;
}

.brand strong {
  display: block;
  font-size: 17px;
  letter-spacing: 0;
}

.brand span {
  display: block;
  margin-top: 3px;
  color: rgba(237, 247, 245, 0.72);
  font-size: 12px;
}

.side-menu {
  display: grid;
  gap: 6px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 42px;
  padding: 0 12px;
  border-radius: 8px;
  color: rgba(237, 247, 245, 0.78);
  text-decoration: none;
  transition: background 0.18s ease, color 0.18s ease, transform 0.18s ease;
}

.menu-item:hover,
.menu-item.active {
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  transform: translateX(2px);
}

.main-area {
  min-width: 0;
  flex: 1;
}

.topbar {
  position: sticky;
  z-index: 5;
  top: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  min-height: 72px;
  padding: 14px 26px;
  border-bottom: 1px solid rgba(219, 230, 230, 0.92);
  background: rgba(248, 252, 251, 0.88);
  backdrop-filter: blur(18px);
}

.topbar-title {
  font-size: 18px;
  font-weight: 750;
}

.topbar-subtitle {
  margin-top: 4px;
  color: var(--muted);
  font-size: 13px;
}

.top-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.page-content {
  padding: 24px;
}

@media (max-width: 940px) {
  .app-layout {
    display: block;
  }

  .sidebar {
    position: relative;
    width: 100%;
    min-height: auto;
  }

  .side-menu {
    grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
  }

  .topbar {
    align-items: flex-start;
    flex-direction: column;
  }

  .page-content {
    padding: 16px;
  }
}
</style>
