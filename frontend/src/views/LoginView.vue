<template>
  <div class="login-page">
    <div class="login-card">
      <section class="brand-panel">
        <div class="brand-copy">
          <span class="eyebrow">项目物资仓储与调拨平台</span>
          <h1>让采购入库、项目调拨、出库领用和盘点调整形成一条清晰链路</h1>
          <p>面向工程项目和企业采购团队，沉淀真实库存、调拨审批与仓库执行记录，降低物资错配和库存失控风险。</p>
        </div>
        <div class="workflow-card">
          <div class="flow-step active">采购入库</div>
          <div class="flow-line"></div>
          <div class="flow-step">项目申请</div>
          <div class="flow-line"></div>
          <div class="flow-step">仓库出库</div>
          <div class="flow-line"></div>
          <div class="flow-step">领用确认</div>
        </div>
        <div class="metric-grid">
          <div>
            <strong>8</strong>
            <span>核心业务模块</span>
          </div>
          <div>
            <strong>4</strong>
            <span>岗位权限角色</span>
          </div>
          <div>
            <strong>100%</strong>
            <span>库存流转留痕</span>
          </div>
        </div>
      </section>

      <section class="form-panel">
        <div class="form-inner">
          <h2>{{ mode === 'login' ? '登录工作台' : '创建领用账号' }}</h2>
          <p>{{ mode === 'login' ? '进入平台处理台账、调拨与盘点任务' : '新账号将默认为领用人员角色' }}</p>
          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-position="top"
            size="large"
            @keyup.enter="submit"
          >
            <el-form-item label="用户名" prop="userName">
              <el-input v-model.trim="form.userName" placeholder="请输入用户名" autocomplete="username" />
            </el-form-item>
            <el-form-item v-if="mode === 'register'" label="姓名" prop="displayName">
              <el-input v-model.trim="form.displayName" placeholder="请输入姓名" autocomplete="name" />
            </el-form-item>
            <el-form-item v-if="mode === 'register'" label="手机号" prop="phone">
              <el-input v-model.trim="form.phone" placeholder="可选，填写后需格式正确" autocomplete="tel" />
            </el-form-item>
            <el-form-item v-if="mode === 'register'" label="邮箱" prop="email">
              <el-input v-model.trim="form.email" placeholder="可选，填写后需格式正确" autocomplete="email" />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" autocomplete="current-password" />
            </el-form-item>
            <el-button class="submit-btn" type="primary" size="large" :loading="loading" @click="submit">
              {{ mode === 'login' ? '登录平台' : '完成注册' }}
            </el-button>
          </el-form>
          <div class="switch-line">
            <span>{{ mode === 'login' ? '还没有账号？' : '已有账号？' }}</span>
            <el-button link type="primary" @click="toggleMode">{{ mode === 'login' ? '注册领用人员' : '返回登录' }}</el-button>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { showSuccess } from '../utils/request'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const formRef = ref()
const loading = ref(false)
const mode = ref('login')

const form = reactive({
  userName: '',
  displayName: '',
  phone: '',
  email: '',
  password: ''
})

const validatePhone = (rule, value, callback) => {
  if (!value) return callback()
  if (!/^1?\d{6,20}$/.test(value)) return callback(new Error('手机号格式不正确'))
  callback()
}

const validateEmail = (rule, value, callback) => {
  if (!value) return callback()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) return callback(new Error('邮箱格式不正确'))
  callback()
}

const rules = {
  userName: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 64, message: '用户名长度需为 3 到 64 个字符', trigger: 'blur' }
  ],
  displayName: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 2, max: 64, message: '姓名长度需为 2 到 64 个字符', trigger: 'blur' }
  ],
  phone: [{ validator: validatePhone, trigger: 'blur' }],
  email: [{ validator: validateEmail, trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 64, message: '密码长度需为 6 到 64 个字符', trigger: 'blur' }
  ]
}

const toggleMode = () => {
  mode.value = mode.value === 'login' ? 'register' : 'login'
  formRef.value?.clearValidate()
}

const submit = async () => {
  await formRef.value.validate()
  loading.value = true
  try {
    if (mode.value === 'login') {
      await auth.login({ userName: form.userName, password: form.password })
      showSuccess('登录成功')
      router.replace(route.query.redirect || '/dashboard')
    } else {
      await auth.register({
        userName: form.userName,
        displayName: form.displayName,
        phone: form.phone || null,
        email: form.email || null,
        password: form.password
      })
      showSuccess('注册成功，请登录')
      mode.value = 'login'
      form.password = ''
    }
  } catch (error) {
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  --page-padding: 34px;
  min-height: 100dvh;
  display: grid;
  place-items: center;
  padding: var(--page-padding);
  background:
    radial-gradient(circle at 18% 18%, rgba(15, 118, 110, 0.18), transparent 30%),
    radial-gradient(circle at 82% 12%, rgba(37, 99, 235, 0.14), transparent 26%),
    linear-gradient(135deg, #e8f2f1, #f7faf9 48%, #e9f2f6);
}

.login-card {
  width: min(clamp(1060px, 78vw, 1280px), calc(100vw - var(--page-padding) * 2));
  min-height: min(clamp(600px, 68dvh, 740px), calc(100dvh - var(--page-padding) * 2));
  display: grid;
  grid-template-columns: minmax(560px, 1.08fr) minmax(420px, 0.92fr);
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.78);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.76);
  box-shadow: var(--shadow);
}

.brand-panel {
  display: grid;
  align-content: space-between;
  gap: 28px;
  padding: 54px;
  color: #eefdfa;
  background:
    linear-gradient(135deg, rgba(13, 55, 60, 0.92), rgba(12, 83, 81, 0.88)),
    linear-gradient(90deg, rgba(255, 255, 255, 0.08) 1px, transparent 1px);
}

.eyebrow {
  display: inline-flex;
  margin-bottom: 18px;
  color: #7de1d2;
  font-weight: 700;
}

.brand-copy h1 {
  max-width: 660px;
  margin: 0;
  font-size: clamp(34px, 3.1vw, 48px);
  line-height: 1.14;
  letter-spacing: 0;
}

.brand-copy p {
  max-width: 610px;
  margin: 18px 0 0;
  color: rgba(238, 253, 250, 0.78);
  font-size: 16px;
  line-height: 1.8;
}

.workflow-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 18px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.08);
}

.flow-step {
  white-space: nowrap;
  font-size: 14px;
  font-weight: 700;
}

.flow-step.active {
  color: #8ff0e2;
}

.flow-line {
  height: 1px;
  flex: 1;
  min-width: 24px;
  background: rgba(255, 255, 255, 0.24);
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.metric-grid > div {
  padding: 18px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.1);
}

.metric-grid strong {
  display: block;
  font-size: 26px;
}

.metric-grid span {
  display: block;
  margin-top: 8px;
  color: rgba(238, 253, 250, 0.76);
  font-size: 13px;
}

.form-panel {
  display: grid;
  place-items: center;
  padding: 44px;
  background: rgba(255, 255, 255, 0.92);
}

.form-inner {
  width: 100%;
  max-width: 456px;
}

.form-inner h2 {
  margin: 0;
  font-size: 28px;
  letter-spacing: 0;
}

.form-inner p {
  margin: 8px 0 28px;
  color: var(--muted);
}

.submit-btn {
  width: 100%;
  height: 46px;
  margin-top: 4px;
}

.switch-line {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 6px;
  margin-top: 18px;
  color: var(--muted);
}

@media (max-width: 960px) {
  .login-card {
    grid-template-columns: 1fr;
    width: min(720px, calc(100vw - 32px));
  }

  .brand-panel {
    padding: 34px;
  }
}

@media (max-width: 640px) {
  .login-page {
    --page-padding: 14px;
  }

  .brand-panel {
    padding: 26px;
  }

  .workflow-card,
  .metric-grid {
    display: none;
  }

  .form-panel {
    padding: 28px 22px;
  }
}
</style>
