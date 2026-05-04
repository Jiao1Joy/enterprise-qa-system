/**
 * 认证相关API
 */
import request from './request'

export const authApi = {
  /**
   * 用户登录
   * @param {string} username - 用户名
   * @param {string} password - 密码
   */
  login(username, password) {
    return request.post('/auth/login', { username, password })
  },
  
  /**
   * 用户注册
   * @param {object} data - 注册信息
   */
  register(data) {
    return request.post('/auth/register', data)
  },
  
  /**
   * 用户登出
   */
  logout() {
    return request.post('/auth/logout')
  },
  
  /**
   * 获取用户信息
   */
  getUserInfo() {
    return request.get('/auth/info')
  },
  
  /**
   * 修改密码
   * @param {string} oldPassword - 原密码
   * @param {string} newPassword - 新密码
   */
  changePassword(oldPassword, newPassword) {
    return request.post('/auth/change-password', {
      old_password: oldPassword,
      new_password: newPassword
    })
  }
}
