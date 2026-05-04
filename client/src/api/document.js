/**
 * 文档相关API
 */
import request from './request'

export const documentApi = {
  /**
   * 上传文档
   * @param {FormData} formData - 包含文件的表单数据
   */
  upload(formData) {
    return request.post('/document/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  
  /**
   * 获取文档列表
   * @param {object} params - 查询参数
   */
  getList(params) {
    return request.get('/document/list', { params })
  },
  
  /**
   * 获取文档详情
   * @param {number} docId - 文档ID
   */
  getDetail(docId) {
    return request.get(`/document/${docId}`)
  },
  
  /**
   * 删除文档
   * @param {number} docId - 文档ID
   */
  delete(docId) {
    return request.delete(`/document/${docId}`)
  },
  
  /**
   * 获取分类列表
   */
  getCategories() {
    return request.get('/document/categories')
  },
  
  /**
   * 添加分类
   * @param {object} data - 分类信息
   */
  addCategory(data) {
    return request.post('/document/category', data)
  },
  
  /**
   * 更新分类
   * @param {number} categoryId - 分类ID
   * @param {object} data - 分类信息
   */
  updateCategory(categoryId, data) {
    return request.put(`/document/category/${categoryId}`, data)
  },
  
  /**
   * 删除分类
   * @param {number} categoryId - 分类ID
   */
  deleteCategory(categoryId) {
    return request.delete(`/document/category/${categoryId}`)
  }
}
