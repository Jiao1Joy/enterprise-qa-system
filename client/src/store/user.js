/**
 * 用户状态管理模块
 * 管理用户登录状态、用户信息和令牌
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || 'null'))
  
  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 1)
  const username = computed(() => userInfo.value?.username || '')
  const realName = computed(() => userInfo.value?.real_name || '')
  
  /**
   * 设置用户登录信息
   * @param {string} newToken - JWT令牌
   * @param {object} user - 用户信息
   */
  function setLoginInfo(newToken, user) {
    token.value = newToken
    userInfo.value = user
    localStorage.setItem('token', newToken)
    localStorage.setItem('userInfo', JSON.stringify(user))
  }
  
  /**
   * 清除登录信息
   */
  function clearLoginInfo() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }
  
  /**
   * 用户登录
   * @param {string} username - 用户名
   * @param {string} password - 密码
   * @returns {Promise} 登录结果
   */
  async function login(username, password) {
    const res = await authApi.login(username, password)
    if (res.code === 200) {
      setLoginInfo(res.data.token, res.data.user)
    }
    return res
  }
  
  /**
   * 用户登出
   */
  async function logout() {
    try {
      await authApi.logout()
    } catch (e) {
      console.error('登出请求失败', e)
    }
    clearLoginInfo()
  }
  
  /**
   * 获取用户信息
   */
  async function fetchUserInfo() {
    const res = await authApi.getUserInfo()
    if (res.code === 200) {
      userInfo.value = res.data
      localStorage.setItem('userInfo', JSON.stringify(res.data))
    }
    return res
  }
  
  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    username,
    realName,
    setLoginInfo,
    clearLoginInfo,
    login,
    logout,
    fetchUserInfo
  }
})
