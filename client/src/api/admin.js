/**
 * 管理员相关API
 */
import request from './request'

export const adminApi = {
  /**
   * 获取用户列表
   * @param {object} params - 查询参数
   */
  getUsers(params) {
    return request.get('/admin/users', { params })
  },
  
  /**
   * 添加用户
   * @param {object} data - 用户信息
   */
  addUser(data) {
    return request.post('/admin/user', data)
  },
  
  /**
   * 更新用户
   * @param {number} userId - 用户ID
   * @param {object} data - 用户信息
   */
  updateUser(userId, data) {
    return request.put(`/admin/user/${userId}`, data)
  },
  
  /**
   * 删除用户
   * @param {number} userId - 用户ID
   */
  deleteUser(userId) {
    return request.delete(`/admin/user/${userId}`)
  },
  
  /**
   * 重置用户密码
   * @param {number} userId - 用户ID
   * @param {string} newPassword - 新密码
   */
  resetPassword(userId, newPassword) {
    return request.post(`/admin/user/${userId}/reset-password`, { new_password: newPassword })
  },
  
  /**
   * 获取统计数据
   */
  getStatistics() {
    return request.get('/admin/statistics')
  },
  
  /**
   * 获取问答趋势图表数据
   * @param {number} days - 天数
   */
  getQuestionsChart(days) {
    return request.get('/admin/chart/questions', { params: { days } })
  },
  
  /**
   * 获取分类分布图表数据
   */
  getCategoriesChart() {
    return request.get('/admin/chart/categories')
  },
  
  /**
   * 获取用户活跃度图表数据
   * @param {number} days - 天数
   */
  getUsersChart(days) {
    return request.get('/admin/chart/users', { params: { days } })
  },
  
  /**
   * 获取系统日志
   * @param {object} params - 查询参数
   */
  getLogs(params) {
    return request.get('/admin/logs', { params })
  }
}
