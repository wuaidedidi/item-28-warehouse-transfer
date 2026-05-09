<template>
  <div class="page-shell">
    <div class="page-title-row">
      <div>
        <h1>个人中心</h1>
        <p>维护个人资料和登录密码，资料更新后会同步到右上角账号信息。</p>
      </div>
    </div>

    <section class="profile-grid">
      <div class="content-card profile-card">
        <h2>个人资料</h2>
        <el-form ref="profileRef" :model="profileForm" :rules="profileRules" label-position="top">
          <div class="profile-form">
            <el-form-item label="用户名">
              <el-input v-model="profileForm.userName" disabled />
            </el-form-item>
            <el-form-item label="角色">
              <el-input :model-value="roleLabel" disabled />
            </el-form-item>
            <el-form-item label="姓名" prop="displayName">
              <el-input v-model.trim="profileForm.displayName" placeholder="请输入姓名" />
            </el-form-item>
            <el-form-item label="手机号" prop="phone">
              <el-input v-model.trim="profileForm.phone" placeholder="可选，填写后需格式正确" />
            </el-form-item>
            <el-form-item label="邮箱" prop="email" class="wide-field">
              <el-input v-model.trim="profileForm.email" placeholder="可选，填写后需格式正确" />
            </el-form-item>
          </div>
        </el-form>
        <el-button type="primary" :loading="savingProfile" @click="saveProfile">保存资料</el-button>
      </div>

      <div class="content-card profile-card">
        <h2>修改密码</h2>
        <el-form ref="passwordRef" :model="passwordForm" :rules="passwordRules" label-position="top" class="password-form">
          <el-form-item label="原密码" prop="oldPassword">
            <el-input v-model="passwordForm.oldPassword" type="password" show-password placeholder="请输入原密码" />
          </el-form-item>
          <el-form-item label="新密码" prop="newPassword">
            <el-input v-model="passwordForm.newPassword" type="password" show-password placeholder="请输入新密码" />
          </el-form-item>
        </el-form>
        <el-button type="primary" :loading="savingPassword" @click="savePassword">更新密码</el-button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watchEffect } from 'vue'
import { authApi } from '../api'
import { roleLabels, useAuthStore } from '../stores/auth'
import { showSuccess } from '../utils/request'

const auth = useAuthStore()
const profileRef = ref()
const passwordRef = ref()
const savingProfile = ref(false)
const savingPassword = ref(false)
const roleLabel = computed(() => roleLabels[auth.user?.role] || '-')

const profileForm = reactive({ userName: '', displayName: '', phone: '', email: '' })
const passwordForm = reactive({ oldPassword: '', newPassword: '' })

watchEffect(() => {
  profileForm.userName = auth.user?.userName || ''
  profileForm.displayName = auth.user?.displayName || ''
  profileForm.phone = auth.user?.phone || ''
  profileForm.email = auth.user?.email || ''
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

const profileRules = {
  displayName: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ validator: validatePhone, trigger: 'blur' }],
  email: [{ validator: validateEmail, trigger: 'blur' }]
}

const passwordRules = {
  oldPassword: [
    { required: true, message: '请输入原密码', trigger: 'blur' },
    { min: 6, max: 64, message: '密码长度需为 6 到 64 个字符', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 64, message: '密码长度需为 6 到 64 个字符', trigger: 'blur' }
  ]
}

const saveProfile = async () => {
  await profileRef.value.validate()
  savingProfile.value = true
  try {
    await auth.updateProfile({
      displayName: profileForm.displayName,
      phone: profileForm.phone || null,
      email: profileForm.email || null
    })
    showSuccess('个人资料已更新')
  } catch (error) {
  } finally {
    savingProfile.value = false
  }
}

const savePassword = async () => {
  await passwordRef.value.validate()
  savingPassword.value = true
  try {
    await authApi.changePassword(passwordForm)
    showSuccess('密码已更新')
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
  } catch (error) {
  } finally {
    savingPassword.value = false
  }
}
</script>

<style scoped>
.profile-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(360px, 0.8fr);
  gap: 16px;
}

.profile-card {
  padding: 22px;
}

.profile-card h2 {
  margin: 0 0 18px;
  font-size: 18px;
}

.profile-form {
  max-width: 980px;
  display: grid;
  grid-template-columns: repeat(2, minmax(280px, 420px));
  gap: 4px 18px;
}

.wide-field {
  max-width: 560px;
}

.password-form {
  max-width: 440px;
}

@media (max-width: 980px) {
  .profile-grid,
  .profile-form {
    grid-template-columns: 1fr;
  }
}
</style>
